#!/bin/bash
module_name=$1

snake_case=$module_name

pascal_case=$(echo $module_name | sed -r 's/(^|_)([a-z])/\U\2/g')

camel_case=$(echo $pascal_case | sed -r 's/^([A-Z])/\L\1/')

kebab_case=$(echo $module_name | sed 's/_/-/g')

# Create module directory
mkdir -p app/modules/$module_name

# Create __init__.py
cat > app/modules/$module_name/__init__.py << EOL
from app.modules.$module_name.controller import ${pascal_case}Controller


router = ${pascal_case}Controller().router

__all__ = ["router"]
EOL

# Create entity.py
cat > app/modules/$module_name/entity.py << EOL
from sqlalchemy import (
    Column,
)
from app.core.base_entity import BaseEntity
from app.core.database import Base

class ${pascal_case}(Base, BaseEntity):
    __tablename__ = '${snake_case}'
    pass
EOL

# Create schema.py
cat > app/modules/$module_name/schema.py << EOL
import datetime
from typing import Optional
from pydantic import BaseModel


class ${pascal_case}Base(BaseModel):
    pass


class ${pascal_case}Create(${pascal_case}Base):
    pass


class ${pascal_case}Update(${pascal_case}Base):
    pass


class ${pascal_case}Response(${pascal_case}Base):
    id: str
    created_at: datetime.datetime
    updated_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True
EOL

# Create repository.py
cat > app/modules/$module_name/repository.py << EOL
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.base_repository import BaseRepository
from app.modules.$module_name.entity import ${pascal_case}


class ${pascal_case}Repository(BaseRepository[${pascal_case}]):
    def __init__(self, db: AsyncSession):
        super().__init__(${pascal_case}, db)

EOL

# Create service.py
cat > app/modules/$module_name/service.py << EOL
from app.core.base_service import BaseService
from app.modules.$module_name.repository import ${pascal_case}Repository
from app.modules.$module_name.entity import ${pascal_case}
from app.modules.$module_name.schema import ${pascal_case}Create, ${pascal_case}Update


class ${pascal_case}Service(BaseService):
    def __init__(self, repository: ${pascal_case}Repository):
        self.repository = repository

    async def find_all(self):
        return await self.repository.find_all()

    async def find_by_id(self, id: str):
        return await self.repository.find_by_id(id)

    async def create(self, ${snake_case}_create: ${pascal_case}Create):
        ${snake_case} = ${pascal_case}(**${snake_case}_create.model_dump())
        return await self.repository.create(${snake_case})

    async def update(self, id: str, ${snake_case}_update: ${pascal_case}Update):
        ${snake_case} = ${pascal_case}(id=id, **${snake_case}_update.model_dump())
        return await self.repository.update(id, ${snake_case})

    async def delete(self, id: str):
        return await self.repository.delete(id)
EOL

# Create dependencies.py
cat > app/modules/$module_name/dependencies.py << EOL
"""
Dependencies for ${module_name} module.
Contains dependency injection functions for services and repositories.
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.service_dependencies import create_service_dependency
from app.modules.$module_name.service import ${pascal_case}Service
from app.modules.$module_name.repository import ${pascal_case}Repository


# Service dependency
get_${snake_case}_service = create_service_dependency(${pascal_case}Service, ${pascal_case}Repository)


# Repository dependency (if needed separately)
async def get_${snake_case}_repository(db: AsyncSession = Depends(get_db)) -> ${pascal_case}Repository:
    """Dependency that returns ${pascal_case}Repository instance"""
    return ${pascal_case}Repository(db)
EOL

# Create controller.py
cat > app/modules/$module_name/controller.py << EOL
from fastapi import APIRouter, Depends, HTTPException
from typing import List
import logging
from fastapi_restful.cbv import cbv
from fastapi_restful.inferring_router import InferringRouter
from app.modules.$module_name.schema import ${pascal_case}Create, ${pascal_case}Update, ${pascal_case}Response
from app.modules.$module_name.service import ${pascal_case}Service
from app.modules.$module_name.dependencies import get_${snake_case}_service

router = InferringRouter(tags=["${snake_case}"], prefix="/${kebab_case}")

@cbv(router)
class ${pascal_case}Controller:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    @router.get("/", response_model=List[${pascal_case}Response])
    async def find_all(self, service: ${pascal_case}Service = Depends(get_${snake_case}_service)):
        self.logger.info("Finding all ${snake_case}")
        result = await service.find_all()
        self.logger.info(f"Found {len(result)} ${snake_case}")
        return result

    @router.get("/{id}", response_model=${pascal_case}Response)
    async def find_by_id(self, id: str, service: ${pascal_case}Service = Depends(get_${snake_case}_service)):
        self.logger.info(f"Finding ${snake_case} with id: {id}")
        result = await service.find_by_id(id)
        if not result:
            self.logger.warning(f"${pascal_case} with id {id} not found")
            raise HTTPException(status_code=404, detail="${pascal_case} not found")
        self.logger.info(f"Found ${snake_case} with id: {id}")
        return result

    @router.post("/", response_model=${pascal_case}Response, status_code=201)
    async def create(self, body: ${pascal_case}Create, service: ${pascal_case}Service = Depends(get_${snake_case}_service)):
        self.logger.info("Creating new ${snake_case}")
        result = await service.create(body)
        self.logger.info(f"Created ${snake_case} with id: {result.id}")
        return result

    @router.put("/{id}", response_model=${pascal_case}Response)
    async def update(self, id: str, body: ${pascal_case}Update, service: ${pascal_case}Service = Depends(get_${snake_case}_service)):
        self.logger.info(f"Updating ${snake_case} with id: {id}")
        result = await service.update(id, body)
        if not result:
            self.logger.warning(f"${pascal_case} with id {id} not found for update")
            raise HTTPException(status_code=404, detail="${pascal_case} not found")
        self.logger.info(f"Updated ${snake_case} with id: {id}")
        return result

    @router.delete("/{id}", status_code=204)
    async def delete(self, id: str, service: ${pascal_case}Service = Depends(get_${snake_case}_service)):
        self.logger.info(f"Deleting ${snake_case} with id: {id}")
        result = await service.delete(id)
        if not result:
            self.logger.warning(f"${pascal_case} with id {id} not found for deletion")
            raise HTTPException(status_code=404, detail="${pascal_case} not found")
        self.logger.info(f"Deleted ${snake_case} with id: {id}")


${snake_case}_controller = ${pascal_case}Controller()
EOL

echo "Module $module_name created successfully!"
