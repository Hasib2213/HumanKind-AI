"""
Wrapper around Google Gemini API.
Used to generate meditation / affirmation scripts.
"""

import google.generativeai as genai
from config import settings

# Initialise once at import time
genai.configure(api_key=settings.GEMINI_API_KEY)
_model = genai.GenerativeModel("gemini-3-flash-preview")


# ─── Mini-Meditation mode → mood mapping ──────────────────────────────────────
_MODE_TO_MOOD: dict[str, str] = {
    "Quick Calm"          : "suddenly overwhelmed and needing instant stress relief",
    "Confidence Boost"    : "low on confidence and needing to rebuild self-belief",
    "Let It Go"           : "burdened by emotional weight and needing to release it",
    "Focus Reset"         : "scattered and distracted and needing mental clarity",
    "Anxiety Ease"        : "anxious and searching for a calm center",
    "Before Sleep"        : "restless and trying to drift into peaceful sleep",
    "Morning Energy"      : "groggy in the morning and needing an energised start",
    "Be Kind to Yourself" : "self-critical and in need of self-compassion",
    "Stress Reset"        : "deeply stressed and overwhelmed",
}


async def generate_mini_meditation_script(mode: str) -> str:
    """
    Generate a ~60-second guided meditation script
    tailored to the given mode.
    """
    user_mood = _MODE_TO_MOOD.get(mode, mode)
    prompt = (
        f"Generate a 60-second meditation script for a user who is feeling {user_mood}. "
        "The script should be calming, spoken in second person ('you / your'), "
        "use gentle breathing cues, and end on a positive note. "
        "Do NOT include any stage directions, timestamps, or markdown formatting — "
        "only the spoken words."
    )
    response = await _model.generate_content_async(prompt)
    return response.text.strip()


# ─── AI Meditation mood descriptions ──────────────────────────────────────────
_MOOD_DESCRIPTIONS: dict[str, str] = {
    "Happy"     : "joyful and wanting to deepen and savour that happiness",
    "Good"      : "generally good and wanting to maintain positive energy",
    "Confident" : "confident and wanting to reinforce that inner strength",
    "Sad"       : "sad and in need of gentle comfort and hope",
    "Stressed"  : "very stressed and overwhelmed by daily pressures",
    "Sleepy"    : "sleepy and wanting to ease into restful, quality sleep",
}


async def generate_ai_meditation_script(mood: str) -> str:
    """
    Generate a ~2-minute guided meditation script
    tailored to the given emotional mood.
    """
    mood_desc = _MOOD_DESCRIPTIONS.get(mood, mood)
    prompt = (
        f"Generate a 2 minute meditation script for a user who is feeling {mood_desc}. "
        "The script should be immersive and soothing, spoken in second person ('you / your'), "
        "include guided breathing, body relaxation, and visualisation elements. "
        "End with an empowering affirmation relevant to the mood. "
        "Do NOT include any stage directions, timestamps, or markdown formatting — "
        "only the spoken words."
    )
    response = await _model.generate_content_async(prompt)
    return response.text.strip()
