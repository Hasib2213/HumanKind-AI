"""
POST /api/mini_meditation

Body: { "mode": "<MiniMeditationMode>" }

Workflow:
  1. Accept one of 9 pre-defined modes.
  2. Build a 60-second meditation script via Gemini.
  3. Convert script to speech via ElevenLabs.
  4. Persist the record in MongoDB.
  5. Return { mode, script, voice }.

Available modes:
  Quick Calm | Confidence Boost | Let It Go | Focus Reset | Anxiety Ease |
  Before Sleep | Morning Energy | Be Kind to Yourself | Stress Reset
"""

from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from models import MiniMeditationRequest, MiniMeditationResponse, MeditationRecord
from services import (
    generate_mini_meditation_script,
    text_to_speech_base64,
    get_db,
)

router = APIRouter()


@router.post(
    "/mini_meditation",
    response_model=MiniMeditationResponse,
    summary="Generate a 60-second guided meditation by mode",
)
async def mini_meditation(body: MiniMeditationRequest):
    mode = body.mode.value

    # ── 1. Generate script with Gemini ────────────────────────────────────────
    try:
        script = await generate_mini_meditation_script(mode)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Gemini script generation failed: {exc}")

    # ── 2. Convert script → voice (ElevenLabs) ────────────────────────────────
    try:
        voice_b64 = await text_to_speech_base64(script)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"ElevenLabs TTS failed: {exc}")

    # ── 3. Save to MongoDB ────────────────────────────────────────────────────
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

    # ── 4. Return response ────────────────────────────────────────────────────
    return MiniMeditationResponse(
        mode=mode,
        script=script,
        voice=voice_b64,
    )
