from pydantic import BaseModel
from typing import Optional
from enum import Enum
from datetime import datetime


# ─── Enums ────────────────────────────────────────────────────────────────────

class MiniMeditationMode(str, Enum):
    QUICK_CALM       = "Quick Calm"
    CONFIDENCE_BOOST = "Confidence Boost"
    LET_IT_GO        = "Let It Go"
    FOCUS_RESET      = "Focus Reset"
    ANXIETY_EASE     = "Anxiety Ease"
    BEFORE_SLEEP     = "Before Sleep"
    MORNING_ENERGY   = "Morning Energy"
    BE_KIND          = "Be Kind to Yourself"
    STRESS_RESET     = "Stress Reset"


class AIMeditationMood(str, Enum):
    HAPPY      = "Happy"
    GOOD       = "Good"
    CONFIDENT  = "Confident"
    SAD        = "Sad"
    STRESSED   = "Stressed"
    SLEEPY     = "Sleepy"


# ─── Request Bodies ───────────────────────────────────────────────────────────

class MiniMeditationRequest(BaseModel):
    mode: MiniMeditationMode


class AIMeditationRequest(BaseModel):
    mood: AIMeditationMood


# ─── Response Bodies ──────────────────────────────────────────────────────────

class AffirmationResponse(BaseModel):
    affirmation_text: str
    voice: str                # base64-encoded mp3 audio


class MiniMeditationResponse(BaseModel):
    mode: str
    script: str
    voice: str                # base64-encoded mp3 audio


class AIMeditationResponse(BaseModel):
    mood: str
    script1: str
    voice1: str
    script2: str
    voice2: str


# ─── MongoDB Document Shapes (for saving records) ────────────────────────────

class AffirmationRecord(BaseModel):
    affirmation_text: str
    voice: Optional[str] = None
    created_at: datetime


class MeditationRecord(BaseModel):
    endpoint: str             # "mini_meditation" | "AI_Meditation"
    mode_or_mood: str
    script: Optional[str] = None
    voice: Optional[str] = None
    script1: Optional[str] = None
    voice1: Optional[str] = None
    script2: Optional[str] = None
    voice2: Optional[str] = None
    created_at: datetime



class ThoughtReplacementResponse(BaseModel):
    negative_thought: str
    positive_thought: str



class ThoughtReplacementRecord(BaseModel):
    negative_thought: str
    positive_thought: str
    created_at: datetime

