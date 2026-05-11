"""
POST /api/daily_affirmation

Workflow:
  1. Generate a fresh affirmation via OpenAI.
  2. Convert it to speech via OpenAI TTS.
  3. Persist the record in MongoDB.
  4. Return { affirmation_text, voice }.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from models import AffirmationResponse, AffirmationRecord
from services import (
    generate_affirmation,
    text_to_speech_base64,
    get_db,
)

router = APIRouter()


@router.post(
    "/daily_affirmation",
    response_model=AffirmationResponse,
    summary="Get today's affirmation with voice",
)
async def daily_affirmation():
    # ── 1. Generate affirmation text via OpenAI ──────────────────────────────
    try:
        affirmation_text = await generate_affirmation()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to generate affirmation: {exc}")

    # ── 2. Convert text → voice (OpenAI TTS) ─────────────────────────────────
    voice_b64 = ""
    try:
        voice_b64 = await text_to_speech_base64(affirmation_text)
    except Exception as exc:
        # Graceful fallback: If TTS fails, we still want to return the text.
        print(f"⚠️ OpenAI TTS failed, continuing without voice: {exc}")


    # ── 3. Save to MongoDB ────────────────────────────────────────────────────
    try:
        db = get_db()
        record = AffirmationRecord(
            affirmation_text=affirmation_text,
            created_at=datetime.now(timezone.utc),
        )
        await db["affirmations"].insert_one(record.model_dump())
    except Exception:
        pass  # DB failure should NOT break the response

    # ── 4. Return response ────────────────────────────────────────────────────
    return AffirmationResponse(
        affirmation_text=affirmation_text,
        voice=voice_b64,
    )
