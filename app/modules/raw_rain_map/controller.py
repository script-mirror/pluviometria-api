from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.modules.raw_rain_map.schema import RawRainMapCreate, RawRainMapUpdate, RawRainMapResponse
from app.modules.raw_rain_map.service import RawRainMapService
from app.modules.raw_rain_map.repository import RawRainMapRepository
from app.core.database import get_db_session


class RawRainMapController:
    def __init__(self):
        self.router = APIRouter(tags=["raw_rain_map"], prefix="/raw-rain-map")
        self.setup_routes()

    def setup_routes(self):
        @self.router.get("/", response_model=List[RawRainMapResponse])
        async def find_all(db_session: AsyncSession = Depends(get_db_session)):
            repository = RawRainMapRepository(db_session)
            service = RawRainMapService(repository)
            return await service.find_all()

        @self.router.get("/{id}", response_model=RawRainMapResponse)
        async def find_by_id(id: str, db_session: AsyncSession = Depends(get_db_session)):
            repository = RawRainMapRepository(db_session)
            service = RawRainMapService(repository)
            result = await service.find_by_id(id)
            if not result:
                raise HTTPException(status_code=404, detail="RawRainMap not found")
            return result

        @self.router.post("/", response_model=RawRainMapResponse, status_code=201)
        async def create(rawRainMap_create: RawRainMapCreate, db_session: AsyncSession = Depends(get_db_session)):
            repository = RawRainMapRepository(db_session)
            service = RawRainMapService(repository)
            return await service.create(rawRainMap_create)

        @self.router.put("/{id}", response_model=RawRainMapResponse)
        async def update(id: str, rawRainMap_update: RawRainMapUpdate, db_session: AsyncSession = Depends(get_db_session)):
            repository = RawRainMapRepository(db_session)
            service = RawRainMapService(repository)
            result = await service.update(id, rawRainMap_update)
            if not result:
                raise HTTPException(status_code=404, detail="RawRainMap not found")
            return result

        @self.router.delete("/{id}", status_code=204)
        async def delete(id: str, db_session: AsyncSession = Depends(get_db_session)):
            repository = RawRainMapRepository(db_session)
            service = RawRainMapService(repository)
            result = await service.delete(id)
            if not result:
                raise HTTPException(status_code=404, detail="RawRainMap not found")


raw_rain_map_controller = RawRainMapController()
