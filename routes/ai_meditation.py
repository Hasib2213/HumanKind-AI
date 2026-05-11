"""
POST /api/AI_Meditation

Body: { "mood": "<AIMeditationMood>" }

Workflow:
  1. Accept one of 6 emotional moods.
  2. Build a ~2-minute meditation script via Gemini.
  3. Convert script to speech via ElevenLabs.
  4. Persist the record in MongoDB.
  5. Return { mood, script, voice }.

Available moods: Happy | Good | Confident | Sad | Stressed | Sleepy
"""

from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from models import AIMeditationRequest, AIMeditationResponse, MeditationRecord
from services import (
    generate_ai_meditation_script,
    text_to_speech_base64,
    get_db,
)

router = APIRouter()


@router.post(
    "/AI_Meditation",
    response_model=AIMeditationResponse,
    summary="Generate a 2-minute guided meditation by mood",
)
async def ai_meditation(body: AIMeditationRequest):
    mood = body.mood.value

    # ── 1. Generate script with Gemini ────────────────────────────────────────
    try:
        script = await generate_ai_meditation_script(mood)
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
            endpoint="AI_Meditation",
            mode_or_mood=mood,
            script=script,
            created_at=datetime.now(timezone.utc),
        )
        await db["meditations"].insert_one(record.model_dump())
    except Exception:
        pass

    # ── 4. Return response ────────────────────────────────────────────────────
    return AIMeditationResponse(
        mood=mood,
        script=script,
        voice=voice_b64,
    )
