"""
POST /api/daily_affirmation

Workflow:
  1. Generate a fresh affirmation via OpenAI.
  2. Convert it to speech via OpenAI TTS.
  3. Save MP3 to static directory.
  4. Persist the record in MongoDB.
  5. Return { affirmation_text, voice (URL) }.
"""

from datetime import datetime, timezone
from pathlib import Path
import uuid
from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from models import AffirmationResponse, AffirmationRecord
from services import (
    generate_affirmation,
    text_to_speech_bytes,
    get_db,
    upload_audio_to_s3,
)


router = APIRouter()


@router.post(
    "/daily_affirmation",
    response_model=AffirmationResponse,
    summary="Get today's affirmation with voice",
)
async def daily_affirmation(request: Request):
    # ── 1. Generate affirmation text via OpenAI ──────────────────────────────
    try:
        affirmation_text = await generate_affirmation()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to generate affirmation: {exc}")

    # ── 2. Convert text → voice (OpenAI TTS) ─────────────────────────────────
    try:
        audio_bytes = await text_to_speech_bytes(affirmation_text)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to generate audio: {exc}")

    # ── 3. Upload MP3 to S3 ───────────────────────────────────────────────────
    try:
        filename = f"affirmation_{uuid.uuid4()}.mp3"
        voice_url = await run_in_threadpool(upload_audio_to_s3, audio_bytes, filename)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to upload audio to S3: {exc}")

    # ── 4. Save to MongoDB ────────────────────────────────────────────────────
    try:
        db = get_db()
        record = AffirmationRecord(
            affirmation_text=affirmation_text,
            voice=voice_url,
            created_at=datetime.now(timezone.utc),
        )
        await db["affirmations"].insert_one(record.model_dump())
    except Exception:
        pass  # DB failure should NOT break the response

    # ── 5. Return response with URL ───────────────────────────────────────────
    return AffirmationResponse(
        affirmation_text=affirmation_text,
        voice=voice_url,
    )

