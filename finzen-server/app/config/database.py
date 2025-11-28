import motor.motor_asyncio
from app.config.settings import settings
from typing import Optional

# Global database client
client: Optional[motor.motor_asyncio.AsyncIOMotorClient] = None
db: Optional[motor.motor_asyncio.AsyncIOMotorDatabase] = None

async def connect_to_mongo():
    """Connect to MongoDB on app startup"""
    global client, db
    try:
        client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGODB_URI)
        db = client[settings.DATABASE_NAME]
        # Test connection
        await client.admin.command('ping')
        print("✅ Connected to MongoDB successfully!")
        print(f" Database: {settings.DATABASE_NAME}")
        print(f" URI: {settings.MONGODB_URI[:50]}...")
        return True
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        return False

async def close_mongo_connection():
    """Close MongoDB connection on app shutdown"""
    global client, db
    if client is not None:
        client.close()
        print("✅ Closed MongoDB connection")

def get_database():
    """Get database instance (dependency injection)"""
    if db is None:
        raise RuntimeError("Database not initialized. Call connect_to_mongo() first.")
    return db