from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import settings


class MongoDB:
    client: AsyncIOMotorClient = None
    db: AsyncIOMotorDatabase = None


mongodb = MongoDB()


async def get_mongo_db() -> AsyncIOMotorDatabase:
    if mongodb.db is None:
        mongodb.client = AsyncIOMotorClient(settings.MONGO_URL)
        mongodb.db = mongodb.client[settings.MONGO_DB]
    return mongodb.db


async def connect_to_mongo():
    mongodb.client = AsyncIOMotorClient(settings.MONGO_URL)
    mongodb.db = mongodb.client[settings.MONGO_DB]
    print(f"Connected to MongoDB: {settings.MONGO_DB}")


async def close_mongo_connection():
    if mongodb.client:
        mongodb.client.close()
        print("Closed MongoDB connection")
