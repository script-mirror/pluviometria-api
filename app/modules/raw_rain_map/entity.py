from sqlalchemy import (
    Column,
    String,
    DateTime,
)
from app.core.base_entity import BaseEntity


class RawRainMap(BaseEntity):
    modelo = Column(String(100), nullable=False)
    s3key = Column(String(100), nullable=True)
    rodada = Column(DateTime(timezone=True), nullable=False)
