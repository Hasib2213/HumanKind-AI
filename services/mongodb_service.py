from motor.motor_asyncio import AsyncIOMotorClient
from config import settings

client: AsyncIOMotorClient = None
db = None


async def connect_to_mongo():
    """Open the MongoDB connection (called on app startup)."""
    global client, db
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]
    print(f"✅  MongoDB connected  →  {settings.MONGODB_URL}/{settings.DATABASE_NAME}")


async def close_mongo_connection():
    """Close the MongoDB connection (called on app shutdown)."""
    global client
    if client:
        client.close()
        print("🔌  MongoDB connection closed.")


def get_db():
    return db
