"""
POST /api/thought_replacement

Workflow:
  1. Generate negative and positive thought replacement using OpenAI.
  2. Save record in MongoDB.
  3. Return JSON response.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from models import ThoughtReplacementResponse, ThoughtReplacementRecord
from services import (
    generate_thought_replacement,
    get_db,
)

router = APIRouter()


@router.post(
    "/thought_replacement",
    response_model=ThoughtReplacementResponse,
    summary="Generate a thought replacement pair (negative to positive)",
)
async def thought_replacement():
    try:
        thoughts = await generate_thought_replacement()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI thought replacement generation failed: {exc}")

    neg_thought = thoughts.get("negative_thought", "")
    pos_thought = thoughts.get("positive_thought", "")

    # Save to MongoDB
    try:
        db = get_db()
        record = ThoughtReplacementRecord(
            negative_thought=neg_thought,
            positive_thought=pos_thought,
            created_at=datetime.now(timezone.utc),
        )
        await db["thought_replacements"].insert_one(record.model_dump())
    except Exception:
        pass  # DB failure should NOT break the response

    return ThoughtReplacementResponse(
        negative_thought=neg_thought,
        positive_thought=pos_thought,
    )

