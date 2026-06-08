"""
Wellness API — FastAPI entry point
===================================
Endpoints
─────────
POST  /api/daily_affirmation   → OpenAI affirmation + OpenAI TTS
POST  /api/mini_meditation      → 60-sec OpenAI script + OpenAI TTS
POST  /api/AI_Meditation        → 2-min OpenAI script  + OpenAI TTS

Run:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from services.mongodb_service import connect_to_mongo, close_mongo_connection
from routes import (
    affirmation_router,
    mini_meditation_router,
    ai_meditation_router,
    thought_replacement_router,
)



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
        "A mindfulness backend powered by **OpenAI**.\n\n"
        "Every audio response is returned as a **URL** to an MP3 file "
        "in the `voice` field — access the URL directly to download and play the audio."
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

# Create static directory if it doesn't exist
static_dir = Path("static")
static_dir.mkdir(exist_ok=True)

# Mount static files directory for serving MP3s
app.mount("/static", StaticFiles(directory="static"), name="static")


# ─── Routes ───────────────────────────────────────────────────────────────────

app.include_router(affirmation_router,    prefix="/api", tags=["Daily Affirmation"])
app.include_router(mini_meditation_router, prefix="/api", tags=["Mini Meditation"])
app.include_router(ai_meditation_router,   prefix="/api", tags=["AI Meditation"])
app.include_router(thought_replacement_router, prefix="/api", tags=["Thought Replacement"])



# ─── Health check ─────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "Wellness API is running"}
