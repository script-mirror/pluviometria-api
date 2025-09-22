from fastapi import Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from fastapi_restful.cbv import cbv
from fastapi_restful.inferring_router import InferringRouter
from typing import List, Optional
import logging
import datetime
import io

from app.modules.raw_rain_map.schema import RawRainMapCreate, RawRainMapUpdate, RawRainMapResponse
from app.modules.raw_rain_map.service import RawRainMapService, get_raw_rain_map_service, get_raw_rain_map_service_no_s3
from app.modules.raw_rain_map.exceptions import RawRainMapNotFoundError, RawRainMapException

router = InferringRouter(tags=["raw_rain_map"], prefix="/raw-rain-map")

@cbv(router)
class RawRainMapController:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    @router.get("/", response_model=List[RawRainMapResponse])
    async def find_all(self, service: RawRainMapService = Depends(get_raw_rain_map_service_no_s3)):
        self.logger.info("Finding all raw rain maps")
        result = await service.find_all()
        self.logger.info(f"Found {len(result)} raw rain maps")
        return result

    @router.get("/{id}", response_model=RawRainMapResponse)
    async def find_by_id(self, id: str, service: RawRainMapService = Depends(get_raw_rain_map_service_no_s3)):
        self.logger.info(f"Finding raw rain map with id: {id}")
        
        try:
            result = await service.find_by_id(id)
            self.logger.info(f"Found raw rain map with id: {id}")
            return result
        except RawRainMapNotFoundError:
            self.logger.warning(f"Raw rain map with id {id} not found")
            raise HTTPException(status_code=404, detail="RawRainMap not found")
        except RawRainMapException as e:
            self.logger.error(f"RawRainMap error: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")
        except Exception as e:
            self.logger.error(f"Unexpected error: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")

    @router.get("/{id}/download")
    async def download_file(
        self, 
        id: str, 
        service: RawRainMapService = Depends(get_raw_rain_map_service)
    ):
        self.logger.info(f"Downloading file for raw rain map with id: {id}")
        
        try:
            raw_rain_map = await service.find_by_id(id)
            
            if not raw_rain_map.s3key:
                self.logger.warning(f"No file associated with raw rain map id: {id}")
                raise HTTPException(status_code=404, detail="No file associated with this raw rain map")
            
            self.logger.info(f"Downloading file from S3 with key: {raw_rain_map.s3key}")
            file_content = service.s3_service.get_file(raw_rain_map.s3key)
            
            # Usa o método para extrair o nome original do arquivo (sem o ID)
            filename = service.s3_service.get_original_filename(raw_rain_map.s3key)
            
            self.logger.info(f"Successfully prepared file download for raw rain map id: {id} with filename: {filename}")
            
            return StreamingResponse(
                io.BytesIO(file_content),
                media_type="application/octet-stream",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )
            
        except RawRainMapNotFoundError:
            self.logger.warning(f"Raw rain map with id {id} not found")
            raise HTTPException(status_code=404, detail="RawRainMap not found")
        except Exception as e:
            self.logger.error(f"Error downloading file for raw rain map {id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Error downloading file")

    @router.post("/", response_model=RawRainMapResponse, status_code=201)
    async def create(
        self,
        modelo: str = Form(...),
        rodada: datetime.datetime = Form(...),
        file: Optional[UploadFile] = File(None),
        service: RawRainMapService = Depends(get_raw_rain_map_service)
    ):  
        rawRainMapCreate = RawRainMapCreate(modelo=modelo, rodada=rodada)
        self.logger.info(f"Creating new raw rain map with date: {rawRainMapCreate.rodada}")
        try:
            file_content = None
            if file:
                self.logger.info(f"Processing file upload: {file.filename}")
                file_content = await file.read()
            else:
                self.logger.info("No file uploaded with this request")
                
            result = await service.create(rawRainMapCreate, file_content, file.filename)
            self.logger.info(f"Successfully created raw rain map with id: {result.id}")
            return result
        except RawRainMapException as e:
            self.logger.error(f"RawRainMap error during creation: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            self.logger.error(f"Unexpected error during creation: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")

    @router.put("/{id}", response_model=RawRainMapResponse)
    async def update(
        self, 
        id: str, 
        rawRainMapUpdate: RawRainMapUpdate, 
        service: RawRainMapService = Depends(get_raw_rain_map_service_no_s3)
    ):
        self.logger.info(f"Updating raw rain map with id: {id}")
        
        try:
            result = await service.update(id, rawRainMapUpdate)
            self.logger.info(f"Successfully updated raw rain map with id: {id}")
            return result
        except RawRainMapNotFoundError:
            self.logger.warning(f"Raw rain map with id {id} not found for update")
            raise HTTPException(status_code=404, detail="RawRainMap not found")
        except RawRainMapException as e:
            self.logger.error(f"RawRainMap error during update: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            self.logger.error(f"Unexpected error during update: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")

    @router.delete("/{id}", status_code=204)
    async def delete(self, id: str, service: RawRainMapService = Depends(get_raw_rain_map_service)):
        self.logger.info(f"Deleting raw rain map with id: {id}")
        try:
            result = await service.delete(id)
            self.logger.info(f"Successfully deleted raw rain map with id: {id}")
            return result
        except RawRainMapNotFoundError:
            self.logger.warning(f"Raw rain map with id {id} not found for deletion")
            raise HTTPException(status_code=404, detail="RawRainMap not found")
        except RawRainMapException as e:
            self.logger.error(f"RawRainMap error during deletion: {str(e)}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            self.logger.error(f"Unexpected error during deletion: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")

