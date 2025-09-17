from typing import TypeVar, Generic, List, Optional
from app.core.base_repository import BaseRepository

RepositoryType = TypeVar("RepositoryType", bound=BaseRepository)


class BaseService(Generic[RepositoryType]):
    def __init__(self, repository: RepositoryType):
        self.repository = repository

    async def create(self, obj_in: dict):
        return await self.repository.create(obj_in)

    async def get(self, id: int):
        return await self.repository.get(id)

    async def get_all(self, skip: int = 0, limit: int = 100):
        return await self.repository.get_all(skip, limit)

    async def update(self, id: int, obj_in: dict):
        return await self.repository.update(id, obj_in)

    async def delete(self, id: int) -> bool:
        return await self.repository.delete(id)
