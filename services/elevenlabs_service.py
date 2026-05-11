"""
ElevenLabs Text-to-Speech service.
Converts a text string to audio and returns it as a base64-encoded string.
"""

import base64
import httpx
from config import settings

_TTS_URL = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

_HEADERS = {
    "xi-api-key": settings.ELEVENLABS_API_KEY,
    "Content-Type": "application/json",
    "Accept": "audio/mpeg",
}

_VOICE_SETTINGS = {
    "stability": 0.55,
    "similarity_boost": 0.75,
    "style": 0.0,
    "use_speaker_boost": True,
}


async def text_to_speech_base64(text: str, voice_id: str | None = None) -> str:
    """
    Sends *text* to ElevenLabs TTS and returns a base64-encoded MP3 string.

    Args:
        text:     The text to convert.
        voice_id: Optional override; falls back to settings.ELEVENLABS_VOICE_ID.

    Returns:
        Base64-encoded MP3 audio string (no data-URI prefix).

    Raises:
        httpx.HTTPStatusError: on non-2xx response from ElevenLabs.
    """
    vid = voice_id or settings.ELEVENLABS_VOICE_ID
    url = _TTS_URL.format(voice_id=vid)

    payload = {
        "text": text,
        "model_id": "eleven_turbo_v2",   # supports many languages incl. Bangla-accented English
        "voice_settings": _VOICE_SETTINGS,
    }

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(url, json=payload, headers=_HEADERS)
        resp.raise_for_status()
        audio_bytes: bytes = resp.content

    return base64.b64encode(audio_bytes).decode("utf-8")
