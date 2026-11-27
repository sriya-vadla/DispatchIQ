
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class ProductCreate(BaseModel):
    product_name: str
    category: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    unit_price: float = Field(ge=0)
    weight: Optional[float] = None
    dimensions: Optional[str] = None
    stock_quantity: int = Field(default=0, ge=0)


class ProductUpdate(BaseModel):
    product_name: Optional[str] = None
    category: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    unit_price: Optional[float] = Field(default=None, ge=0)
    weight: Optional[float] = None
    dimensions: Optional[str] = None
    stock_quantity: Optional[int] = Field(default=None, ge=0)
    status: Optional[str] = None


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    product_name: str
    category: Optional[str] = None
    sku: Optional[str] = None
    unit_price: float
    weight: Optional[float] = None
    stock_quantity: Optional[int] = None
    status: Optional[str] = None
