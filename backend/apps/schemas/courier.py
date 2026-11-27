
from pydantic import BaseModel, ConfigDict
from typing import Optional


class CourierCreate(BaseModel):
    courier_name: str
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    service_type: Optional[str] = None


class CourierUpdate(BaseModel):
    courier_name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    service_type: Optional[str] = None
    status: Optional[str] = None


class CourierResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    courier_id: int
    courier_name: str
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    service_type: Optional[str] = None
    status: Optional[str] = None
