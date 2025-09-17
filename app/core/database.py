import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from app.core.config import settings


DATABASE_URL = f"mysql+aiomysql://{settings.db_user}:{settings.db_password}@{settings.db_host}:{settings.db_port}/pluviometria"

engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300
)


async def wait_for_db():
    max_retries = 30
    retry_count = 0
    while retry_count < max_retries:
        try:
            async with engine.begin() as conn:
                await conn.execute("SELECT 1")
            print("Database connection established")
            break
        except Exception as e:
            retry_count += 1
            print(
                f"Database connection attempt {retry_count}/{max_retries} failed: {e}")
            await asyncio.sleep(2)
    else:
        raise Exception("Could not connect to database after maximum retries")

AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)
Base = declarative_base()


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()