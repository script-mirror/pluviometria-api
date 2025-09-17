from sqlalchemy import (
    Column,
    String,
    DateTime,
)
from app.core.base_entity import BaseEntity
from app.core.database import Base

class RawRainMap(Base, BaseEntity):
    __tablename__ = "raw_rain_map"
    
    modelo = Column(String(100), nullable=False)
    s3key = Column(String(100), nullable=True)
    rodada = Column(DateTime(timezone=True), nullable=False)
