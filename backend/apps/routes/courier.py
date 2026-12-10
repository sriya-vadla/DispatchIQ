
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from apps.database import get_db
from apps.dependencies.authorization import require_permission
from apps.models.courier import Courier
from apps.models.user import User
from apps.schemas.courier import (
    CourierCreate,
    CourierUpdate,
    CourierResponse,
)

router = APIRouter(prefix="/couriers", tags=["Couriers"])


@router.post("/", response_model=CourierResponse, status_code=201)
def create_courier(
    data: CourierCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write")),
):
    courier = Courier(
        **data.model_dump(),
        company_id=current_user.company_id,
        status="Active",
    )

    db.add(courier)
    db.commit()
    db.refresh(courier)

    return courier


@router.get("/", response_model=list[CourierResponse])
def get_couriers(
    search: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    query = db.query(Courier).filter(
        Courier.company_id == current_user.company_id
    )

    if search:
        query = query.filter(
            Courier.courier_name.ilike(f"%{search}%")
            | Courier.service_type.ilike(f"%{search}%")
        )

    return query.order_by(
        Courier.courier_id.desc()
    ).offset(
        (page - 1) * limit
    ).limit(limit).all()


@router.get("/{courier_id}", response_model=CourierResponse)
def get_courier(
    courier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    courier = db.query(Courier).filter(
        Courier.courier_id == courier_id,
        Courier.company_id == current_user.company_id,
    ).first()

    if not courier:
        raise HTTPException(
            status_code=404,
            detail="Courier not found.",
        )

    return courier


@router.put("/{courier_id}", response_model=CourierResponse)
def update_courier(
    courier_id: int,
    data: CourierUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write")),
):
    courier = db.query(Courier).filter(
        Courier.courier_id == courier_id,
        Courier.company_id == current_user.company_id,
    ).first()

    if not courier:
        raise HTTPException(
            status_code=404,
            detail="Courier not found.",
        )

    updates = data.model_dump(exclude_unset=True)

    if "status" in updates and updates["status"] not in {"Active", "Inactive"}:
        raise HTTPException(
            status_code=422,
            detail="Status must be Active or Inactive.",
        )

    for key, value in updates.items():
        setattr(courier, key, value)

    db.commit()
    db.refresh(courier)

    return courier


@router.patch("/{courier_id}/deactivate")
def deactivate_courier(
    courier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:write")),
):
    courier = db.query(Courier).filter(
        Courier.courier_id == courier_id,
        Courier.company_id == current_user.company_id,
    ).first()

    if not courier:
        raise HTTPException(
            status_code=404,
            detail="Courier not found.",
        )

    courier.status = "Inactive"

    db.commit()

    return {"message": "Courier deactivated successfully."}
