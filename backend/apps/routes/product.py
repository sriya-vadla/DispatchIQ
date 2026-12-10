
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from apps.database import get_db
from apps.models.product import Product
from apps.models.user import User
from apps.dependencies.authorization import require_permission
from apps.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write"))
):
    if data.sku:
        existing = db.query(Product).filter(
            Product.company_id == current_user.company_id,
            Product.sku == data.sku
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="SKU already exists in this company"
            )

    product_data = data.model_dump()
    product_data["company_id"] = current_user.company_id

    product = Product(**product_data)

    db.add(product)
    db.commit()
    db.refresh(product)

    return product


@router.get("/", response_model=list[ProductResponse])
def get_products(
    search: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read"))
):
    query = db.query(Product).filter(
        Product.company_id == current_user.company_id,
        Product.status == "Available"
    )

    if search:
        query = query.filter(
            Product.product_name.ilike(f"%{search}%")
            | Product.category.ilike(f"%{search}%")
            | Product.sku.ilike(f"%{search}%")
        )

    return query.order_by(Product.product_id).offset(
        (page - 1) * limit
    ).limit(limit).all()


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read"))
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.company_id == current_user.company_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write"))
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.company_id == current_user.company_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    updates = data.model_dump(exclude_unset=True)

    if "company_id" in updates:
        raise HTTPException(
            status_code=400,
            detail="Company ownership cannot be changed"
        )

    if "sku" in updates and updates["sku"]:
        existing = db.query(Product).filter(
            Product.company_id == current_user.company_id,
            Product.sku == updates["sku"],
            Product.product_id != product_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="SKU already exists in this company"
            )

    for key, value in updates.items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)

    return product


@router.patch("/{product_id}/deactivate")
def deactivate_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write"))
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.company_id == current_user.company_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.status = "Inactive"
    db.commit()

    return {"message": "Product deactivated successfully"}
