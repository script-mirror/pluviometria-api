"""
Dependencies for raw_rain_map module.
Contains dependency injection functions for services and repositories.
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.service_dependencies import (
    create_service_dependency_with_external_deps,
    create_service_dependency
)
from app.modules.raw_rain_map.service import RawRainMapService
from app.modules.raw_rain_map.repository import RawRainMapRepository
from app.modules.s3.service import S3Service
from app.modules.s3.repository import S3Repository
from app.modules.s3.path_builder import S3PathBuilder


def create_s3_dependencies():
    """Factory function for S3 dependencies"""
    s3_path_builder = S3PathBuilder("wx-chuva-vazao", "raw-rain-maps")
    s3_repository = S3Repository(s3_path_builder)
    s3_service = S3Service(s3_repository)
    return {"s3_service": s3_service}


# Service dependency with S3
get_raw_rain_map_service = create_service_dependency_with_external_deps(
    RawRainMapService, 
    RawRainMapRepository, 
    create_s3_dependencies
)

# Service dependency without S3 (for operations that don't need S3)
get_raw_rain_map_service_no_s3 = create_service_dependency(
    RawRainMapService, 
    RawRainMapRepository,
    s3_service=None
)


# Repository dependency (if needed separately)
async def get_raw_rain_map_repository(db: AsyncSession = Depends(get_db)) -> RawRainMapRepository:
    """Dependency that returns RawRainMapRepository instance"""
    return RawRainMapRepository(db)
