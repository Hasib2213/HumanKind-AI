"""
Wellness API — FastAPI entry point
===================================
Endpoints
─────────
POST  /api/daily_affirmation   → fetch web affirmation + ElevenLabs voice
POST  /api/mini_meditation      → 60-sec Gemini script + ElevenLabs voice
POST  /api/AI_Meditation        → 2-min Gemini script  + ElevenLabs voice

Run:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from services.mongodb_service import connect_to_mongo, close_mongo_connection
from routes import affirmation_router, mini_meditation_router, ai_meditation_router


# ─── Lifespan (startup / shutdown) ───────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    yield
    await close_mongo_connection()


# ─── App factory ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="🧘 Wellness app",
    description=(
        "A mindfulness backend powered by **Gemini** and **ElevenLabs**.\n\n"
        "Every audio response is returned as a **base64-encoded MP3** string "
        "in the `voice` field — decode it on the client side to play the audio."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Allow all origins in development; restrict in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Routes ───────────────────────────────────────────────────────────────────

app.include_router(affirmation_router,    prefix="/api", tags=["Daily Affirmation"])
app.include_router(mini_meditation_router, prefix="/api", tags=["Mini Meditation"])
app.include_router(ai_meditation_router,   prefix="/api", tags=["AI Meditation"])


# ─── Health check ─────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "Wellness API is running 🧘"}
