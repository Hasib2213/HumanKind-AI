from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GEMINI_API_KEY: str
    ELEVENLABS_API_KEY: str
    ELEVENLABS_VOICE_ID: str = "21m00Tcm4TlvDq8ikWAM"  # ElevenLabs Rachel voice
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "wellness_app"

    class Config:
        env_file = ".env"


settings = Settings()
