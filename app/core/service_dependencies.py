"""
Generic service dependencies for dependency injection.
This module provides factory functions for creating service instances with their dependencies.
"""

from typing import TypeVar, Type, Callable, Any, Dict
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.base_service import BaseService
from app.core.base_repository import BaseRepository

T = TypeVar('T', bound=BaseService)
R = TypeVar('R', bound=BaseRepository)


def create_service_dependency(
    service_class: Type[T],
    repository_class: Type[R],
    **additional_dependencies: Any
) -> Callable[..., T]:
    """
    Creates a dependency function for a service that requires only a repository.
    
    Args:
        service_class: The service class to instantiate
        repository_class: The repository class to instantiate and inject
        **additional_dependencies: Additional dependencies to inject into the service
    
    Returns:
        A dependency function that can be used with FastAPI's Depends()
    """
    async def get_service(db: AsyncSession = Depends(get_db)) -> T:
        repository = repository_class(db)
        return service_class(repository, **additional_dependencies)
    
    return get_service


def create_service_dependency_with_custom_init(
    service_factory: Callable[[AsyncSession], T]
) -> Callable[..., T]:
    """
    Creates a dependency function for services that need custom initialization logic.
    
    Args:
        service_factory: A function that takes AsyncSession and returns a service instance
    
    Returns:
        A dependency function that can be used with FastAPI's Depends()
    """
    async def get_service(db: AsyncSession = Depends(get_db)) -> T:
        return service_factory(db)
    
    return get_service


def create_service_dependency_with_external_deps(
    service_class: Type[T],
    repository_class: Type[R],
    external_deps_factory: Callable[[], Dict[str, Any]]
) -> Callable[..., T]:
    """
    Creates a dependency function for services that need external dependencies (like S3Service).
    
    Args:
        service_class: The service class to instantiate
        repository_class: The repository class to instantiate and inject
        external_deps_factory: A function that returns a dict of external dependencies
    
    Returns:
        A dependency function that can be used with FastAPI's Depends()
    """
    async def get_service(db: AsyncSession = Depends(get_db)) -> T:
        repository = repository_class(db)
        external_deps = external_deps_factory()
        return service_class(repository, **external_deps)
    
    return get_service
