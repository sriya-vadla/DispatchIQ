
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal


class ShipmentCreate(BaseModel):
    order_id: int = Field(gt=0)
    courier_id: int = Field(gt=0)
    region_id: int = Field(gt=0)
    expected_delivery: Optional[date] = None
    shipping_cost: Optional[Decimal] = Field(default=None, ge=0)


class ShipmentUpdate(BaseModel):
    courier_id: Optional[int] = Field(default=None, gt=0)
    region_id: Optional[int] = Field(default=None, gt=0)
    expected_delivery: Optional[date] = None
    actual_delivery: Optional[date] = None
    shipment_status: Optional[str] = None
    shipping_cost: Optional[Decimal] = Field(default=None, ge=0)


class ShipmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    shipment_id: int
    order_id: int
    courier_id: int
    region_id: int
    tracking_number: Optional[str] = None
    dispatch_date: Optional[datetime] = None
    expected_delivery: Optional[date] = None
    actual_delivery: Optional[date] = None
    shipment_status: Optional[str] = None
    shipping_cost: Optional[Decimal] = None
