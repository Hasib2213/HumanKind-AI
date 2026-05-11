# 🧘 Wellness API

FastAPI + MongoDB + Gemini + ElevenLabs দিয়ে তৈরি একটি মাইন্ডফুলনেস ব্যাকএন্ড।
#elevenlabs and gemini api key

---

## 📁 Project Structure

```
wellness_api/
├── main.py                      ← FastAPI app entry point
├── config.py                    ← Environment settings (Pydantic)
├── requirements.txt
├── .env.example                 ← Copy → .env and fill in keys
│
├── models/
│   ├── __init__.py
│   └── schemas.py               ← Pydantic request/response models & enums
│
├── services/
│   ├── __init__.py
│   ├── mongodb_service.py       ← Async MongoDB connection via Motor
│   ├── web_scraper.py           ← Affirmation fetcher (ZenQuotes + HTML fallback)
│   ├── gemini_service.py        ← Gemini script generation
│   └── elevenlabs_service.py    ← ElevenLabs TTS → base64 audio
│
└── routes/
    ├── __init__.py
    ├── affirmation.py           ← POST /api/daily_affirmation
    ├── mini_meditation.py       ← POST /api/mini_meditation
    └── ai_meditation.py         ← POST /api/AI_Meditation
```

---

## ⚡ Quick Start

### 1. Clone & install

```bash
cd wellness_api
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

`.env` ফাইলে এগুলো পূরণ করো:

```env
GEMINI_API_KEY=your_gemini_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM   # Rachel (default) — পরিবর্তন করতে পারো
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=wellness_app
```

> **ElevenLabs Voice ID** পেতে: https://elevenlabs.io/app/voice-lab → কোনো voice খুলে URL থেকে ID কপি করো।

### 3. Run

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Swagger UI: **http://localhost:8000/docs**

---

## 📡 API Endpoints

---

### 1. `POST /api/daily_affirmation`

ওয়েব থেকে একটি affirmation আনে, তারপর ElevenLabs দিয়ে voice বানায়।

**Request:** (body লাগবে না)

```http
POST /api/daily_affirmation
```

**Response:**

```json
{
  "affirmation_text": "You are capable of amazing things.",
  "voice": "<base64-encoded MP3 string>"
}
```

---

### 2. `POST /api/mini_meditation`

একটি mode দাও → Gemini দিয়ে 60-সেকেন্ডের meditation script তৈরি হবে → ElevenLabs voice।

**Request body:**

```json
{
  "mode": "Quick Calm"
}
```

**Available modes:**

| Mode | Purpose |
|------|---------|
| `Quick Calm` | Instant stress relief |
| `Confidence Boost` | Build self-belief |
| `Let It Go` | Release emotional weight |
| `Focus Reset` | Clear your mind |
| `Anxiety Ease` | Find your calm center |
| `Before Sleep` | Drift into peaceful rest |
| `Morning Energy` | Start your day bright |
| `Be Kind to Yourself` | Practice self-compassion |
| `Stress Reset` | Release overwhelm |

**Response:**

```json
{
  "mode": "Quick Calm",
  "script": "Close your eyes and take a slow, deep breath...",
  "voice": "<base64-encoded MP3 string>"
}
```

---

### 3. `POST /api/AI_Meditation`

মুড দাও → Gemini দিয়ে 2-মিনিটের deep meditation script → ElevenLabs voice।

**Request body:**

```json
{
  "mood": "Stressed"
}
```

**Available moods:** `Happy` · `Good` · `Confident` · `Sad` · `Stressed` · `Sleepy`

**Response:**

```json
{
  "mood": "Stressed",
  "script": "Find a comfortable position and gently close your eyes...",
  "voice": "<base64-encoded MP3 string>"
}
```

---

## 🎵 Audio Playback (Frontend)

`voice` field একটি **base64 MP3**। Browser/React-এ এভাবে play করো:

```javascript
const audioSrc = `data:audio/mpeg;base64,${response.voice}`;
const audio = new Audio(audioSrc);
audio.play();
```

---

## 🗄️ MongoDB Collections

| Collection | কী save হয় |
|------------|------------|
| `affirmations` | `affirmation_text`, `created_at` |
| `meditations` | `endpoint`, `mode_or_mood`, `script`, `created_at` |

---

## 🔑 API Keys কোথায় পাবে

| Service | Link |
|---------|------|
| Gemini API Key | https://aistudio.google.com/app/apikey |
| ElevenLabs API Key | https://elevenlabs.io/app/settings/api-keys |
| ElevenLabs Voice IDs | https://elevenlabs.io/app/voice-lab |
