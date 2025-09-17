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
    __tablename__ = ${snake_case}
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

# Create controller.py
cat > app/modules/$module_name/controller.py << EOL
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.modules.$module_name.schema import ${pascal_case}Create, ${pascal_case}Update, ${pascal_case}Response
from app.modules.$module_name.service import ${pascal_case}Service
from app.modules.$module_name.repository import ${pascal_case}Repository
from app.core.database import get_db


class ${pascal_case}Controller:
    def __init__(self):
        self.router = APIRouter(tags=["${snake_case}"], prefix="/${kebab_case}")
        self.setup_routes()

    def setup_routes(self):
        @self.router.get("/", response_model=List[${pascal_case}Response])
        async def find_all(db_session: AsyncSession = Depends(get_db)):
            repository = ${pascal_case}Repository(db_session)
            service = ${pascal_case}Service(repository)
            return await service.find_all()

        @self.router.get("/{id}", response_model=${pascal_case}Response)
        async def find_by_id(id: str, db_session: AsyncSession = Depends(get_db)):
            repository = ${pascal_case}Repository(db_session)
            service = ${pascal_case}Service(repository)
            result = await service.find_by_id(id)
            if not result:
                raise HTTPException(status_code=404, detail="${pascal_case} not found")
            return result

        @self.router.post("/", response_model=${pascal_case}Response, status_code=201)
        async def create(body: ${pascal_case}Create, db_session: AsyncSession = Depends(get_db)):
            repository = ${pascal_case}Repository(db_session)
            service = ${pascal_case}Service(repository)
            return await service.create(body)

        @self.router.put("/{id}", response_model=${pascal_case}Response)
        async def update(id: str, body: ${pascal_case}Update, db_session: AsyncSession = Depends(get_db)):
            repository = ${pascal_case}Repository(db_session)
            service = ${pascal_case}Service(repository)
            result = await service.update(id, body)
            if not result:
                raise HTTPException(status_code=404, detail="${pascal_case} not found")
            return result

        @self.router.delete("/{id}", status_code=204)
        async def delete(id: str, db_session: AsyncSession = Depends(get_db)):
            repository = ${pascal_case}Repository(db_session)
            service = ${pascal_case}Service(repository)
            result = await service.delete(id)
            if not result:
                raise HTTPException(status_code=404, detail="${pascal_case} not found")


${snake_case}_controller = ${pascal_case}Controller()
EOL

echo "Module $module_name created successfully!"
