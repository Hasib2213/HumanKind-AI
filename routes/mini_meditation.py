"""
POST /api/mini_meditation

Body: { "mode": "<MiniMeditationMode>" }

Workflow:
  1. Accept one of 9 pre-defined modes.
  2. Build a 60-second meditation script via OpenAI.
  3. Convert script to speech via OpenAI TTS.
  4. Persist the record in MongoDB.
  5. Return { mode, script, voice }.

Available modes:
  Quick Calm | Confidence Boost | Let It Go | Focus Reset | Anxiety Ease |
  Before Sleep | Morning Energy | Be Kind to Yourself | Stress Reset
"""

from datetime import datetime, timezone
from pathlib import Path
import uuid
from fastapi import APIRouter, HTTPException, Request

from models import MiniMeditationRequest, MiniMeditationResponse, MeditationRecord
from services import (
    generate_mini_meditation_script,
    text_to_speech_bytes,
    get_db,
)

router = APIRouter()


@router.post(
    "/mini_meditation",
    response_model=MiniMeditationResponse,
    summary="Generate a 60-second guided meditation by mode",
)
async def mini_meditation(body: MiniMeditationRequest, request: Request):
    mode = body.mode.value

    # ── 1. Generate script with OpenAI ────────────────────────────────────────
    try:
        script = await generate_mini_meditation_script(mode)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI script generation failed: {exc}")

    # ── 2. Convert script → voice (OpenAI TTS) ────────────────────────────────
    try:
        audio_bytes = await text_to_speech_bytes(script)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI TTS failed: {exc}")

    # ── 3. Save MP3 to static directory ───────────────────────────────────────
    try:
        static_dir = Path("static")
        static_dir.mkdir(exist_ok=True)
        
        filename = f"mini_meditation_{uuid.uuid4()}.mp3"
        filepath = static_dir / filename
        
        with open(filepath, "wb") as f:
            f.write(audio_bytes)
        
        voice_url = str(request.base_url).rstrip("/") + f"/static/{filename}"
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to save audio file: {exc}")

    # ── 4. Save to MongoDB ────────────────────────────────────────────────────
    try:
        db = get_db()
        record = MeditationRecord(
            endpoint="mini_meditation",
            mode_or_mood=mode,
            script=script,
            created_at=datetime.now(timezone.utc),
        )
        await db["meditations"].insert_one(record.model_dump())
    except Exception:
        pass

    # ── 5. Return response ────────────────────────────────────────────────────
    return MiniMeditationResponse(
        mode=mode,
        script=script,
        voice=voice_url,
    )
