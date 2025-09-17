from sqlalchemy.ext.asyncio import AsyncSession
from app.core.base_repository import BaseRepository
from app.modules.raw_rain_map.entity import RawRainMap


class RawRainMapRepository(BaseRepository[RawRainMap]):
    def __init__(self, db: AsyncSession):
        super().__init__(RawRainMap, db)

