import asyncio
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from app.core.config import settings

# Configure logging
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

DATABASE_URL = f"mysql+aiomysql://{settings.db_user}:{settings.db_password}@{settings.db_host}:{settings.db_port}/pluviometria"
logger.info(f"Database URL configured: {DATABASE_URL.replace(settings.db_password, '****')}")

engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300
)


async def wait_for_db():
    max_retries = 30
    retry_count = 0
    logger.info(f"Attempting to connect to database at {settings.db_host}:{settings.db_port}")
    while retry_count < max_retries:
        try:
            async with engine.begin() as conn:
                await conn.execute("SELECT 1")
            logger.info("Database connection established successfully")
            break
        except Exception as e:
            retry_count += 1
            logger.warning(
                f"Database connection attempt {retry_count}/{max_retries} failed: {e}")
            await asyncio.sleep(2)
    else:
        logger.error("Could not connect to database after maximum retries")
        raise Exception("Could not connect to database after maximum retries")

AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)
Base = declarative_base()

# Database session dependency
async def get_db():
    logger.info("Creating new database session")
    session = AsyncSessionLocal()
    try:
        logger.info("Yielding database session")
        yield session
    finally:
        logger.info("Closing database session")
        await session.close()