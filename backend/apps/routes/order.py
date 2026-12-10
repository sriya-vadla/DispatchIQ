
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from apps.database import get_db
from apps.dependencies.authorization import require_permission
from apps.models.customer import Customer
from apps.models.order import Order
from apps.models.product import Product
from apps.models.user import User
from apps.schemas.order import OrderCreate, OrderUpdate, OrderResponse


router = APIRouter(prefix="/orders", tags=["Orders"])

ALLOWED_STATUSES = {
    "Pending",
    "Confirmed",
    "Processing",
    "Shipped",
    "Delivered",
    "Cancelled",
}

ALLOWED_PRIORITIES = {
    "Low",
    "Normal",
    "High",
    "Urgent",
}


def get_active_customer(db: Session, customer_id: int, company_id: int):
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id,
        Customer.company_id == company_id,
        Customer.status == "Active",
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Active customer not found in your company.",
        )

    return customer


def get_available_product(db: Session, product_id: int, company_id: int):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.company_id == company_id,
        Product.status == "Available",
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Available product not found in your company.",
        )

    return product


def get_company_order(db: Session, order_id: int, company_id: int):
    order = db.query(Order).filter(
        Order.order_id == order_id,
        Order.company_id == company_id,
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found.",
        )

    return order


@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write")),
):
    company_id = current_user.company_id

    if data.priority not in ALLOWED_PRIORITIES:
        raise HTTPException(
            status_code=422,
            detail="Invalid priority. Use Low, Normal, High or Urgent.",
        )

    get_active_customer(db, data.customer_id, company_id)

    product = get_available_product(
        db,
        data.product_id,
        company_id,
    )

    total_amount = Decimal(str(product.unit_price)) * data.quantity

    order = Order(
        company_id=company_id,
        customer_id=data.customer_id,
        product_id=data.product_id,
        quantity=data.quantity,
        expected_delivery_date=data.expected_delivery_date,
        priority=data.priority,
        order_status="Pending",
        total_amount=total_amount,
        created_by=current_user.user_id,
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


@router.get("/", response_model=list[OrderResponse])
def get_orders(
    search: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    query = db.query(Order).filter(
        Order.company_id == current_user.company_id
    )

    if search:
        query = query.filter(
            Order.order_status.ilike(f"%{search}%")
            | Order.priority.ilike(f"%{search}%")
        )

    return query.order_by(
        Order.order_id.desc()
    ).offset(
        (page - 1) * limit
    ).limit(limit).all()


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    return get_company_order(
        db,
        order_id,
        current_user.company_id,
    )


@router.put("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    data: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write")),
):
    company_id = current_user.company_id

    order = get_company_order(db, order_id, company_id)

    if order.order_status in {"Shipped", "Delivered", "Cancelled"}:
        raise HTTPException(
            status_code=409,
            detail="This order can no longer be edited.",
        )

    updates = data.model_dump(exclude_unset=True)

    if "priority" in updates and updates["priority"] not in ALLOWED_PRIORITIES:
        raise HTTPException(
            status_code=422,
            detail="Invalid priority. Use Low, Normal, High or Urgent.",
        )

    if "order_status" in updates and updates["order_status"] not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=422,
            detail="Invalid order status.",
        )

    if updates.get("order_status") in {"Shipped", "Delivered", "Cancelled"}:
        raise HTTPException(
            status_code=409,
            detail="Use the shipment workflow or cancellation endpoint for this status.",
        )

    customer_id = updates.get("customer_id", order.customer_id)
    product_id = updates.get("product_id", order.product_id)
    quantity = updates.get("quantity", order.quantity)

    if "customer_id" in updates:
        get_active_customer(db, customer_id, company_id)

    if "product_id" in updates:
        product = get_available_product(db, product_id, company_id)
    else:
        product = db.query(Product).filter(
            Product.product_id == product_id,
            Product.company_id == company_id,
        ).first()

        if not product:
            raise HTTPException(
                status_code=404,
                detail="Product not found in your company.",
            )

    if "product_id" in updates or "quantity" in updates:
        order.total_amount = Decimal(str(product.unit_price)) * quantity

    for key, value in updates.items():
        setattr(order, key, value)

    db.commit()
    db.refresh(order)

    return order


@router.patch("/{order_id}/cancel")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write")),
):
    order = get_company_order(
        db,
        order_id,
        current_user.company_id,
    )

    if order.order_status in {"Shipped", "Delivered", "Cancelled"}:
        raise HTTPException(
            status_code=409,
            detail="This order cannot be cancelled.",
        )

    order.order_status = "Cancelled"

    db.commit()
    db.refresh(order)

    return {
        "message": "Order cancelled successfully.",
        "order_id": order.order_id,
        "order_status": order.order_status,
    }
