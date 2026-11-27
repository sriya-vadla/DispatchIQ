
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Numeric,
    ForeignKey,
    UniqueConstraint,
    func,
)

from apps.database import Base


class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    product_name = Column(String(150), nullable=False)
    category = Column(String(100))
    sku = Column(String(100))
    description = Column(Text)
    unit_price = Column(Numeric(10, 2), nullable=False)
    weight = Column(Numeric(10, 2))
    dimensions = Column(String(100))
    stock_quantity = Column(Integer, server_default="0")
    status = Column(String(20), server_default="Available")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "sku",
            name="uq_products_company_sku"
        ),
        UniqueConstraint(
            "company_id",
            "product_id",
            name="uq_products_company_product"
        ),
    )
