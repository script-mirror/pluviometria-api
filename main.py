from fastapi import FastAPI, Depends
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager

from app.core.dependencies import cognito
from app.core.config import settings
from app.core.database import engine, Base
from app.modules.raw_rain_map import router as raw_rain_map_router
import logging

logging.getLogger("uvicorn").handlers.clear()
auth_scheme = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(lambda _: Base.metadata.create_all(bind=engine.sync_engine, checkfirst=True))
    yield
    await engine.dispose()

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url,
    openapi_url=settings.openapi_url,
    lifespan=lifespan,
)

routers = [
    raw_rain_map_router,
]

@app.get("/")
def health_check():
    return {"status": "ok"}

for router in routers:
    app.include_router(
        router,
        prefix=settings.app_prefix,
        dependencies=[
            Depends(auth_scheme),
            Depends(cognito.auth_required),
        ]
    )
