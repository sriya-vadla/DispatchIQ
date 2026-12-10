
from pydantic import BaseModel, ConfigDict
from typing import Optional


class RegionCreate(BaseModel):
    region_name: str
    zone: Optional[str] = None


class RegionUpdate(BaseModel):
    region_name: Optional[str] = None
    zone: Optional[str] = None


class RegionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    region_id: int
    region_name: str
    zone: Optional[str] = None
