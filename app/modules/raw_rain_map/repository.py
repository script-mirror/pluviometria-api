from sqlalchemy.ext.asyncio import AsyncSession
from app.core.base_repository import BaseRepository
from app.modules.raw_rain_map.entity import RawRainMap
import logging


class RawRainMapRepository(BaseRepository[RawRainMap]):
    def __init__(self, db: AsyncSession):
        super().__init__(RawRainMap, db)
        self.logger = logging.getLogger(__name__)
        self.logger.debug("RawRainMapRepository initialized")
        
    async def find_all(self):
        self.logger.debug("Repository: Finding all raw rain maps")
        return await super().find_all()
        
    async def find_by_id(self, id: str):
        self.logger.debug(f"Repository: Finding raw rain map with id: {id}")
        return await super().find_by_id(id)
        
    async def create(self, entity: RawRainMap):
        self.logger.debug(f"Repository: Creating raw rain map with model: {entity.modelo}")
        entity_dict = entity.__dict__
        if "_sa_instance_state" in entity_dict:
            entity_dict.pop("_sa_instance_state")
        return await super().create(entity_dict)
        
    async def update(self, id: str, entity: RawRainMap):
        self.logger.debug(f"Repository: Updating raw rain map with id: {id}")
        return await super().update(id, entity)
        
    async def delete(self, id: str):
        self.logger.debug(f"Repository: Deleting raw rain map with id: {id}")
        return await super().delete(id)

