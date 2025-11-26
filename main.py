from urllib.parse import quote_plus
from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from datetime import datetime
from database import Database
from helper.logger_config import setup_logger
from router import (
    status_router,
    user_router,
)


# MongoDB connection URL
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

# Create logs directory if it doesn't exist
os.makedirs("logs", exist_ok=True)

# Configure logging
logger = setup_logger("dially.main")

# Test log entry
logger.info("Logging system initialized")

# Add this right after creating the logs directory to test file writing
test_log_message = f"Test log entry at {datetime.now()}\n"
with open(logger.handlers[0].baseFilename, "a") as f:
    f.write(test_log_message)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to MongoDB using the Database class
    app.mongodb_client, app.mongodb = Database.connect()
    logger.info("Connected to MongoDB")
    
    # Initialize collections
    from database import init_collections
    await init_collections(app.mongodb)
    logger.info("Collections initialized")
    
    # redis_client = await RedisController.connect(
    #     host=REDIS_HOST, port=REDIS_PORT, username="default", password=REDIS_PASSWORD
    # )
    # app.redis_controller = RedisController(redis_client, app.mongodb)
    # logger.info("Connected to Redis")
    yield

    # Shutdown: Close MongoDB connection
    app.mongodb_client.close()  # Close the client
    logger.info("Closed MongoDB connection")
    # await app.redis_controller.redis_client.aclose()
    # logger.info("Closed Redis connection")


app = FastAPI(lifespan=lifespan)


# Add logging middleware
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    try:
        logger.info(f"Incoming {request.method} request to {request.url.path}")
        response = await call_next(request)
        logger.info(
            f"Returning {response.status_code} response for {request.method} {request.url.path}"
        )
        return response
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}", exc_info=True)
        raise


origins = os.getenv("ALLOW_ORIGIN_URLS", "").split(",")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,  # Cache preflight requests for 1 hour
)
logger.info("CORS middleware configured")



# Include routers
app.include_router(status_router.router, prefix="/status", tags=["status"])
app.include_router(user_router.router, prefix="/user", tags=["users"])
logger.info("All routers included")


@app.get("/")
async def read_root():
    logger.info("Root endpoint accessed")
    return "Server is running"