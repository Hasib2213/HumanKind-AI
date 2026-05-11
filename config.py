from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OPENAI_API_KEY: str
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "wellness_app"

    class Config:
        env_file = ".env"


settings = Settings()
