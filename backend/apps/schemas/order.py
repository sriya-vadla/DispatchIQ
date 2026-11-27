
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime, date


class OrderCreate(BaseModel):
    customer_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    expected_delivery_date: Optional[date] = None
    priority: str = "Normal"


class OrderUpdate(BaseModel):
    customer_id: Optional[int] = Field(default=None, gt=0)
    product_id: Optional[int] = Field(default=None, gt=0)
    quantity: Optional[int] = Field(default=None, gt=0)
    expected_delivery_date: Optional[date] = None
    priority: Optional[str] = None
    order_status: Optional[str] = None


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_id: int
    customer_id: int
    product_id: int
    quantity: int
    order_date: Optional[datetime] = None
    expected_delivery_date: Optional[date] = None
    order_status: Optional[str] = None
    priority: Optional[str] = None
    total_amount: Optional[float] = None
    created_by: Optional[int] = None
