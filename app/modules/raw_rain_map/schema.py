import datetime
from typing import Optional
from pydantic import BaseModel


class RawRainMapBase(BaseModel):
    modelo: str
    s3key: str
    rodada: datetime.datetime



class RawRainMapCreate(RawRainMapBase):
    modelo: str
    rodada: datetime.datetime


class RawRainMapUpdate(RawRainMapBase):
    pass


class RawRainMapResponse(RawRainMapBase):
    id: str
    created_at: datetime.datetime
    updated_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True
