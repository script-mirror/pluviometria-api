from typing import TypeVar, Generic, List, Optional
from app.core.base_repository import BaseRepository

RepositoryType = TypeVar("RepositoryType", bound=BaseRepository)


class BaseService(Generic[RepositoryType]):
    def __init__(self, repository: RepositoryType):
        self.repository = repository

    async def create(self, obj_in: dict):
        return await self.repository.create(obj_in)

    async def get(self, id: str):
        return await self.repository.find_by_id(id)

    async def get_all(self, skip: int = 0, limit: int = 100):
        return await self.repository.find_all(skip, limit)

    async def update(self, id: str, obj_in: dict):
        return await self.repository.update(id, obj_in)

    async def delete(self, id: str) -> bool:
        return await self.repository.delete(id)
