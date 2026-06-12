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

import asyncio
from datetime import datetime, timezone
from pathlib import Path
import uuid
from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from models import AIMeditationRequest, AIMeditationResponse, MeditationRecord
from services import (
    generate_ai_meditation_script,
    text_to_speech_bytes,
    get_db,
    upload_audio_to_s3,
)


router = APIRouter()


@router.post(
    "/AI_Meditation",
    response_model=AIMeditationResponse,
    summary="Generate two 2-minute guided meditations by mood",
)
async def ai_meditation(body: AIMeditationRequest, request: Request):
    mood = body.mood.value

    # ── 1. Generate scripts with OpenAI ───────────────────────────────────────
    try:
        script1, script2 = await asyncio.gather(
            generate_ai_meditation_script(mood),
            generate_ai_meditation_script(mood)
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI script generation failed: {exc}")

    # ── 2. Convert scripts → voices (OpenAI TTS) ──────────────────────────────
    try:
        audio_bytes1, audio_bytes2 = await asyncio.gather(
            text_to_speech_bytes(script1, voice="nova"),
            text_to_speech_bytes(script2, voice="shimmer")
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI TTS failed: {exc}")

    # ── 3. Upload MP3s to S3 ──────────────────────────────────────────────────
    try:
        filename1 = f"ai_meditation_{uuid.uuid4()}.mp3"
        filename2 = f"ai_meditation_{uuid.uuid4()}.mp3"
        voice_url1, voice_url2 = await asyncio.gather(
            run_in_threadpool(upload_audio_to_s3, audio_bytes1, filename1),
            run_in_threadpool(upload_audio_to_s3, audio_bytes2, filename2)
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to upload audio to S3: {exc}")

    # ── 4. Save to MongoDB ────────────────────────────────────────────────────
    try:
        db = get_db()
        record = MeditationRecord(
            endpoint="AI_Meditation",
            mode_or_mood=mood,
            script1=script1,
            voice1=voice_url1,
            script2=script2,
            voice2=voice_url2,
            created_at=datetime.now(timezone.utc),
        )
        await db["meditations"].insert_one(record.model_dump())
    except Exception:
        pass

    # ── 5. Return response ────────────────────────────────────────────────────
    return AIMeditationResponse(
        mood=mood,
        script1=script1,
        voice1=voice_url1,
        script2=script2,
        voice2=voice_url2,
    )

