"""
Unified OpenAI service for text generation and text-to-speech.
"""

import base64
import json
from openai import AsyncOpenAI
from config import settings


# Initialize client
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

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

# ─── AI Meditation mood descriptions ──────────────────────────────────────────
_MOOD_DESCRIPTIONS: dict[str, str] = {
    "Happy"     : "joyful and wanting to deepen and savour that happiness",
    "Good"      : "generally good and wanting to maintain positive energy",
    "Confident" : "confident and wanting to reinforce that inner strength",
    "Sad"       : "sad and in need of gentle comfort and hope",
    "Stressed"  : "very stressed and overwhelmed by daily pressures",
    "Sleepy"    : "sleepy and wanting to ease into restful, quality sleep",
}


async def generate_affirmation() -> str:
    """
    Generate a short, powerful daily affirmation.
    """
    prompt = (
        "Generate a short, powerful, and inspiring daily affirmation. "
        "It should be one or two sentences maximum. "
        "Do NOT include any introduction or quotation marks."
    )
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=100,
    )
    return response.choices[0].message.content.strip()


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
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=500,
    )
    return response.choices[0].message.content.strip()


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
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=1000,
    )
    return response.choices[0].message.content.strip()


async def text_to_speech_base64(text: str) -> str:
    """
    Sends *text* to OpenAI TTS and returns a base64-encoded MP3 string.
    """
    response = await client.audio.speech.create(
        model="tts-1",
        voice="nova",  # Good neutral voice alloy,voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
        input=text,
    )
    
    # Get audio content as bytes
    audio_bytes = response.content
    return base64.b64encode(audio_bytes).decode("utf-8")


async def text_to_speech_bytes(text: str) -> bytes:
    """
    Sends *text* to OpenAI TTS and returns raw MP3 bytes.
    """
    response = await client.audio.speech.create(
        model="tts-1",
        voice="nova",  # Good neutral voice
        input=text,
    )
    
    # Return raw audio content as bytes
    return response.content


async def generate_thought_replacement() -> dict[str, str]:
    """
    Generate a cognitive thought replacement pair (negative thought & positive/helpful replacement).
    Returns a dictionary with 'negative_thought' and 'positive_thought'.
    """
    prompt = (
        "You are a cognitive behavioral therapy (CBT) assistant.\n"
        "Generate a thought replacement pair. First, generate a common negative, unhelpful, "
        "or irrational thought pattern that someone might have. Then, generate a corresponding positive, "
        "helpful, cheerful, and encouraging replacement thought that promotes growth, success, and well-being.\n\n"
        "You must return the response in a JSON object with exactly the following keys:\n"
        '- "negative_thought": The negative or unhelpful thought.\n'
        '- "positive_thought": The corresponding positive, helpful, and encouraging replacement thought.\n\n'
        "Example output format:\n"
        "{\n"
        '  "negative_thought": "I am not good enough",\n'
        '  "positive_thought": "I am learning and growing every day"\n'
        "}"
    )
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8,
    )
    content = response.choices[0].message.content.strip()
    return json.loads(content)

