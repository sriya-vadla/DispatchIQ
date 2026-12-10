
import secrets
from datetime import date, datetime
from fastapi import Query
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from apps.database import get_db
from apps.dependencies.authorization import require_permission
from apps.models.shipment import Shipment
from apps.models.order import Order
from apps.models.courier import Courier
from apps.models.region import Region
from apps.models.user import User
from apps.schemas.shipment import (
    ShipmentCreate,
    ShipmentUpdate,
    ShipmentResponse,
)


router = APIRouter(prefix="/shipments", tags=["Shipments"])


ALLOWED_STATUSES = {
    "Pending",
    "Dispatched",
    "In Transit",
    "Out for Delivery",
    "Delivered",
    "Failed",
    "Returned",
    "Cancelled",
}


def get_company_shipment(db, shipment_id, company_id):
    shipment = db.query(Shipment).filter(
        Shipment.shipment_id == shipment_id,
        Shipment.company_id == company_id,
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found.",
        )

    return shipment


def validate_courier(db, courier_id, company_id):
    courier = db.query(Courier).filter(
        Courier.courier_id == courier_id,
        Courier.company_id == company_id,
        Courier.status == "Active",
    ).first()

    if not courier:
        raise HTTPException(
            status_code=404,
            detail="Active courier not found in your company.",
        )

    return courier


def validate_region(db, region_id, company_id):
    region = db.query(Region).filter(
        Region.region_id == region_id,
        Region.company_id == company_id,
    ).first()

    if not region:
        raise HTTPException(
            status_code=404,
            detail="Region not found in your company.",
        )

    return region


@router.post("/", response_model=ShipmentResponse, status_code=201)
def create_shipment(
    data: ShipmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write")),
):
    company_id = current_user.company_id

    order = db.query(Order).filter(
        Order.order_id == data.order_id,
        Order.company_id == company_id,
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found in your company.",
        )

    if order.order_status not in {"Confirmed", "Processing"}:
        raise HTTPException(
            status_code=409,
            detail="Only confirmed or processing orders can be shipped.",
        )

    existing_shipment = db.query(Shipment).filter(
        Shipment.company_id == company_id,
        Shipment.order_id == data.order_id,
    ).first()

    if existing_shipment:
        raise HTTPException(
            status_code=409,
            detail="A shipment already exists for this order.",
        )

    validate_courier(db, data.courier_id, company_id)
    validate_region(db, data.region_id, company_id)

    tracking_number = (
        f"DPIQ-{company_id}-{secrets.token_hex(6).upper()}"
    )

    shipment = Shipment(
        company_id=company_id,
        order_id=data.order_id,
        courier_id=data.courier_id,
        region_id=data.region_id,
        tracking_number=tracking_number,
        expected_delivery=data.expected_delivery,
        shipping_cost=data.shipping_cost,
        shipment_status="Pending",
    )

    db.add(shipment)
    db.commit()
    db.refresh(shipment)

    return shipment


@router.get("/", response_model=list[ShipmentResponse])
def get_shipments(
    search: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    query = db.query(Shipment).filter(
        Shipment.company_id == current_user.company_id
    )

    if search:
        query = query.filter(
            Shipment.tracking_number.ilike(f"%{search}%")
            | Shipment.shipment_status.ilike(f"%{search}%")
        )

    return query.order_by(
        Shipment.shipment_id.desc()
    ).offset(
        (page - 1) * limit
    ).limit(limit).all()


@router.get("/tracking/{tracking_number}", response_model=ShipmentResponse)
def track_shipment(
    tracking_number: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    shipment = db.query(Shipment).filter(
        Shipment.tracking_number == tracking_number,
        Shipment.company_id == current_user.company_id,
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found.",
        )

    return shipment


@router.get("/{shipment_id}", response_model=ShipmentResponse)
def get_shipment(
    shipment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    return get_company_shipment(
        db,
        shipment_id,
        current_user.company_id,
    )


@router.put("/{shipment_id}", response_model=ShipmentResponse)
def update_shipment(
    shipment_id: int,
    data: ShipmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write")),
):
    company_id = current_user.company_id

    shipment = get_company_shipment(
        db,
        shipment_id,
        company_id,
    )

    if shipment.shipment_status in {"Delivered", "Cancelled", "Returned"}:
        raise HTTPException(
            status_code=409,
            detail="This shipment can no longer be updated.",
        )

    updates = data.model_dump(exclude_unset=True)

    if "shipment_status" in updates:
        if updates["shipment_status"] not in ALLOWED_STATUSES:
            raise HTTPException(
                status_code=422,
                detail="Invalid shipment status.",
            )

    if "courier_id" in updates:
        validate_courier(db, updates["courier_id"], company_id)

    if "region_id" in updates:
        validate_region(db, updates["region_id"], company_id)

    new_status = updates.get(
        "shipment_status",
        shipment.shipment_status,
    )

    if new_status == "Delivered":
        updates["actual_delivery"] = (
            updates.get("actual_delivery") or date.today()
        )

    if new_status in {
        "Dispatched",
        "In Transit",
        "Out for Delivery",
        "Delivered",
    } and shipment.dispatch_date is None:
        shipment.dispatch_date = datetime.now()

    for key, value in updates.items():
        setattr(shipment, key, value)

    order = db.query(Order).filter(
        Order.order_id == shipment.order_id,
        Order.company_id == company_id,
    ).first()

    if order:
        if new_status in {
            "Dispatched",
            "In Transit",
            "Out for Delivery",
        }:
            order.order_status = "Shipped"
        elif new_status == "Delivered":
            order.order_status = "Delivered"
        elif new_status == "Cancelled":
            order.order_status = "Cancelled"

    db.commit()
    db.refresh(shipment)

    return shipment
