from sqlalchemy import Column, DateTime, CHAR
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class BaseEntity(Base):
    __tablename__ = None

    id = Column(CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
