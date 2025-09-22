import datetime
from typing import Optional
from pydantic import BaseModel


class RawRainMapBase(BaseModel):
    modelo: str
    rodada: datetime.datetime


class RawRainMapCreate(RawRainMapBase):
    """Schema para criação de RawRainMap. s3key será preenchido após upload do arquivo."""
    pass


class RawRainMapUpdate(RawRainMapBase):
    """Schema para atualização completa de RawRainMap."""
    s3key: Optional[str] = None

class RawRainMapPatchS3Key(BaseModel):
    """Schema específico para atualizar apenas a chave S3."""
    s3key: str


class RawRainMapResponse(RawRainMapBase):
    """Schema de resposta com todos os campos do RawRainMap."""
    id: str
    s3key: Optional[str] = None
    created_at: datetime.datetime
    updated_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True
