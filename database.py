from urllib.parse import quote_plus
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional, Tuple
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get MongoDB connection URL and database name from environment variables
DB_NAME = os.getenv("DB_NAME", "myDatabase")
MONGODB_USER = os.getenv("MONGODB_USER", "")
MONGODB_PASSWORD = os.getenv("MONGODB_PASSWORD", "")
MONGODB_HOST = os.getenv("MONGODB_HOST", "localhost")
is_local: bool = os.getenv("IS_LOCAL", "") == "True"

encoded_mongodb_username = quote_plus(MONGODB_USER)
encoded_mongodb_password = quote_plus(MONGODB_PASSWORD)

if not is_local:
    MONGODB_URL = f"mongodb://{encoded_mongodb_username}:{encoded_mongodb_password}@{MONGODB_HOST}"
else:
    MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")


class Database:
    # Use class variables for global state
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorClient] = None

    @classmethod
    def connect(cls) -> Tuple[AsyncIOMotorClient, AsyncIOMotorClient]:
        """Create a database connection if one doesn't exist"""
        if not cls.client:
            cls.client = AsyncIOMotorClient(
                MONGODB_URL,
                maxPoolSize=100,
                minPoolSize=10,
                serverSelectionTimeoutMS=2000,
                connectTimeoutMS=2000,
                socketTimeoutMS=2000,
                tlsAllowInvalidCertificates=True,  # if inside VPC
            )
            cls.db = cls.client[DB_NAME]
        return cls.client, cls.db

    @classmethod
    def close(cls):
        """Close the database connection"""
        if cls.client:
            cls.client.close()
            cls.client = None
            cls.db = None

    @classmethod
    def get_database(cls) -> AsyncIOMotorClient:
        """Get the database instance without connecting if not already connected"""
        return cls.db


async def get_database() -> AsyncIOMotorClient:
    """
    FastAPI dependency to get the database.
    """
    db = Database.get_database()
    if db is None:
        _, db = Database.connect()
        return db
    return db


async def init_collections(db):
    # Create users collection if it doesn't exist
    if "users" not in await db.list_collection_names():
        await db.create_collection("users")
        # Create unique index on emailID for faster queries and uniqueness
        await db.users.create_index("emailID", unique=True)
        # Create index on userID for faster queries
        await db.users.create_index("userID", unique=True)

    # Create unsent_messages collection if it doesn't exist
    if "unsent_messages" not in await db.list_collection_names():
        await db.create_collection("unsent_messages")
        # Create index on userID for faster queries
        await db.unsent_messages.create_index("userID")