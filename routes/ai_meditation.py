"""
POST /api/AI_Meditation

Body: { "mood": "<AIMeditationMood>" }

Workflow:
  1. Accept one of 6 emotional moods.
  2. Build a ~2-minute meditation script via OpenAI.
  3. Convert script to speech via OpenAI TTS.
  4. Persist the record in MongoDB.
  5. Return { mood, script, voice }.

Available moods: Happy | Good | Confident | Sad | Stressed | Sleepy
"""

from datetime import datetime, timezone
from pathlib import Path
import uuid
from fastapi import APIRouter, HTTPException, Request

from models import AIMeditationRequest, AIMeditationResponse, MeditationRecord
from services import (
    generate_ai_meditation_script,
    text_to_speech_bytes,
    get_db,
)

router = APIRouter()


@router.post(
    "/AI_Meditation",
    response_model=AIMeditationResponse,
    summary="Generate a 2-minute guided meditation by mood",
)
async def ai_meditation(body: AIMeditationRequest, request: Request):
    mood = body.mood.value

    # ── 1. Generate script with OpenAI ────────────────────────────────────────
    try:
        script = await generate_ai_meditation_script(mood)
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
        
        filename = f"ai_meditation_{uuid.uuid4()}.mp3"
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
            endpoint="AI_Meditation",
            mode_or_mood=mood,
            script=script,
            created_at=datetime.now(timezone.utc),
        )
        await db["meditations"].insert_one(record.model_dump())
    except Exception:
        pass

    # ── 5. Return response ────────────────────────────────────────────────────
    return AIMeditationResponse(
        mood=mood,
        script=script,
        voice=voice_url,
    )
