from app.modules.raw_rain_map.repository import RawRainMapRepository
from app.modules.raw_rain_map.entity import RawRainMap
from app.modules.raw_rain_map.schema import RawRainMapCreate, RawRainMapUpdate, RawRainMapPatchS3Key
from app.modules.raw_rain_map.exceptions import (
    RawRainMapNotFoundError,
    RawRainMapFileProcessingError,
    RawRainMapS3Error
)
from app.modules.s3.repository import S3Repository
from app.modules.s3.path_builder import S3PathBuilder
from app.modules.s3.service import S3Service
from app.modules.s3.exceptions import S3Exception
from app.core.database import get_db
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
import logging


class RawRainMapService():
    def __init__(self, repository: RawRainMapRepository, s3_service: S3Service = None):
        self.repository = repository
        self.s3_service = s3_service
        self.logger = logging.getLogger(__name__)

    async def find_all(self):
        self.logger.info("Finding all raw rain maps")
        result = await self.repository.find_all()
        self.logger.debug(f"Found {len(result) if result else 0} raw rain maps")
        return result

    async def find_by_id(self, id: str):
        self.logger.info(f"Finding raw rain map {id}")
        result = await self.repository.find_by_id(id)
        if not result:
            self.logger.warning(f"Raw rain map not found {id}")
            raise RawRainMapNotFoundError(id)
        self.logger.debug("Raw rain map found successfully")
        return result

    async def create(self, rawRainMapCreate: RawRainMapCreate, file: bytes, filename: str):
        self.logger.info(f"Creating new raw rain map with model: {rawRainMapCreate.modelo}")
        rawRainMap = RawRainMap(**rawRainMapCreate.model_dump())
        created_entity = await self.repository.create(rawRainMap)

        self.logger.debug(f"Raw rain map created {created_entity.id}")
        
        if file and self.s3_service:
            s3_key = None
            try:
                self.logger.info(f"Uploading file for raw rain map {created_entity.id}")

                self.logger.debug(f"Saving file with name: {filename}")
                s3_key = self.s3_service.save_file(
                    entity_name=created_entity.modelo,
                    entity_id=created_entity.id,
                    filename=filename, 
                    file_content=file
                )
                
                self.logger.info(f"Updating raw rain map with S3 key {s3_key}")
                patch_data = RawRainMapPatchS3Key(s3key=s3_key)
                updated_entity = await self.patch_s3key(created_entity.id, patch_data)
                return updated_entity
            except S3Exception as e:
                self.logger.error(f"S3 error during file upload: {str(e)}")
                try:
                    self.logger.warning(f"Rolling back entity creation due to S3 error {created_entity.id}")
                    await self.repository.delete(created_entity.id)
                except Exception as rollback_error:
                    self.logger.error(f"Failed to rollback entity creation: {str(rollback_error)}")
                raise RawRainMapS3Error(str(e), getattr(e, 's3_key', s3_key))
            except Exception as e:
                self.logger.error(f"Unexpected error during file processing: {str(e)}")
                try:
                    self.logger.warning(f"Rolling back entity creation due to file processing error {created_entity.id}")
                    await self.repository.delete(created_entity.id)
                except Exception as rollback_error:
                    self.logger.error(f"Failed to rollback entity creation: {str(rollback_error)}")
                raise RawRainMapFileProcessingError(str(e))
        
        return created_entity

    async def update(self, id: str, rawRainMapUpdate: RawRainMapUpdate):
        self.logger.info(f"Updating raw rain map {id}")
        existing_entity = await self.repository.find_by_id(id)
        if not existing_entity:
            self.logger.warning(f"Raw rain map not found for update {id}")
            raise RawRainMapNotFoundError(id)
            
        rawRainMap = RawRainMap(id=id, **rawRainMapUpdate.model_dump())
        result = await self.repository.update(id, rawRainMap)
        self.logger.debug("Raw rain map updated successfully")
        return result
        
    async def patch_s3key(self, id: str, patch_data: RawRainMapPatchS3Key):
        self.logger.info(f"Patching S3 key for raw rain map {id}")
        entity = await self.repository.find_by_id(id)
        if not entity:
            self.logger.warning(f"Raw rain map not found for S3 key patching {id}")
            raise RawRainMapNotFoundError(id)
            
        self.logger.debug(f"Setting S3 key {patch_data.s3key}")
        entity.s3key = patch_data.s3key
        result = await self.repository.update(id, entity)
        self.logger.debug("Raw rain map S3 key updated successfully")
        return result

    async def delete(self, id: str):
        self.logger.info(f"Deleting raw rain map {id}")
        entity = await self.repository.find_by_id(id)
        if not entity:
            self.logger.warning(f"Raw rain map not found for deletion {id}")
            raise RawRainMapNotFoundError(id)
            
        s3_key_backup = entity.s3key
        s3_deletion_success = False
        
        if entity.s3key and self.s3_service:
            try:
                self.logger.info(f"Deleting associated S3 file {entity.s3key}")
                self.logger.debug(f"Deleting S3 file {entity.s3key}")
                self.s3_service.delete_file(entity.s3key)
                s3_deletion_success = True
            except S3Exception:
                self.logger.warning(f"Failed to delete S3 file {entity.s3key}")
        try:
            result = await self.repository.delete(id)
            self.logger.debug("Raw rain map deleted successfully")
            return result
        except Exception as e:
            if s3_deletion_success and s3_key_backup:
                self.logger.critical(
                    f"CRITICAL: S3 file was deleted but database deletion failed. "
                    f"Manual intervention required. Entity ID: {id}, "
                    f"S3 key: {s3_key_backup}, "
                    f"Database error: {str(e)}"
                )
            raise e


async def get_raw_rain_map_service(db: AsyncSession = Depends(get_db)) -> RawRainMapService:
    """Dependency que retorna RawRainMapService com S3Service configurado"""
    
    repository = RawRainMapRepository(db)
    
    s3_path_builder = S3PathBuilder("wx-chuva-vazao", "raw-rain-maps")
    s3_repository = S3Repository(s3_path_builder)
    s3_service = S3Service(s3_repository)
    
    return RawRainMapService(repository, s3_service)


async def get_raw_rain_map_service_no_s3(db: AsyncSession = Depends(get_db)) -> RawRainMapService:
    """Dependency que retorna RawRainMapService sem S3Service (para operações que não precisam de S3)"""
    repository = RawRainMapRepository(db)
    return RawRainMapService(repository, None)
