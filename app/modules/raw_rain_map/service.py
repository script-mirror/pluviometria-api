from app.core.base_service import BaseService
from app.modules.raw_rain_map.repository import RawRainMapRepository
from app.modules.raw_rain_map.entity import RawRainMap
from app.modules.raw_rain_map.schema import RawRainMapCreate, RawRainMapUpdate


class RawRainMapService(BaseService):
    def __init__(self, repository: RawRainMapRepository):
        self.repository = repository

    async def find_all(self):
        return await self.repository.find_all()

    async def find_by_id(self, id: str):
        return await self.repository.find_by_id(id)

    async def create(self, rawRainMap_create: RawRainMapCreate):
        rawRainMap = RawRainMap(**rawRainMap_create.model_dump())
        return await self.repository.create(rawRainMap)

    async def update(self, id: str, rawRainMap_update: RawRainMapUpdate):
        rawRainMap = RawRainMap(id=id, **rawRainMap_update.model_dump())
        return await self.repository.update(id, rawRainMap)

    async def delete(self, id: str):
        return await self.repository.delete(id)
