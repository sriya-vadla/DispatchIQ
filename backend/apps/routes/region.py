
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from apps.database import get_db
from apps.dependencies.auth import get_current_company_user
from apps.models.region import Region
from apps.models.user import User
from apps.schemas.region import (
    RegionCreate,
    RegionUpdate,
    RegionResponse,
)

router = APIRouter(prefix="/regions", tags=["Regions"])


@router.post("/", response_model=RegionResponse, status_code=201)
def create_region(
    data: RegionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_company_user),
):
    company_id = current_user.company_id

    existing = db.query(Region).filter(
        Region.company_id == company_id,
        Region.region_name == data.region_name,
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Region already exists in your company.",
        )

    region = Region(
        **data.model_dump(),
        company_id=company_id,
    )

    db.add(region)
    db.commit()
    db.refresh(region)

    return region


@router.get("/", response_model=list[RegionResponse])
def get_regions(
    search: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_company_user),
):
    query = db.query(Region).filter(
        Region.company_id == current_user.company_id
    )

    if search:
        query = query.filter(
            Region.region_name.ilike(f"%{search}%")
            | Region.zone.ilike(f"%{search}%")
        )

    return query.order_by(
        Region.region_id.desc()
    ).offset(
        (page - 1) * limit
    ).limit(limit).all()


@router.get("/{region_id}", response_model=RegionResponse)
def get_region(
    region_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_company_user),
):
    region = db.query(Region).filter(
        Region.region_id == region_id,
        Region.company_id == current_user.company_id,
    ).first()

    if not region:
        raise HTTPException(
            status_code=404,
            detail="Region not found.",
        )

    return region


@router.put("/{region_id}", response_model=RegionResponse)
def update_region(
    region_id: int,
    data: RegionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_company_user),
):
    region = db.query(Region).filter(
        Region.region_id == region_id,
        Region.company_id == current_user.company_id,
    ).first()

    if not region:
        raise HTTPException(
            status_code=404,
            detail="Region not found.",
        )

    updates = data.model_dump(exclude_unset=True)

    if "region_name" in updates:
        existing = db.query(Region).filter(
            Region.company_id == current_user.company_id,
            Region.region_name == updates["region_name"],
            Region.region_id != region_id,
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Region name already exists in your company.",
            )

    for key, value in updates.items():
        setattr(region, key, value)

    db.commit()
    db.refresh(region)

    return region


@router.delete("/{region_id}")
def delete_region(
    region_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_company_user),
):
    region = db.query(Region).filter(
        Region.region_id == region_id,
        Region.company_id == current_user.company_id,
    ).first()

    if not region:
        raise HTTPException(
            status_code=404,
            detail="Region not found.",
        )

    linked_shipment = db.query(
        Region.region_id
    ).filter(
        Region.region_id == region_id,
        Region.company_id == current_user.company_id,
    ).join(
        Region,
        isouter=True,
    ).first()

    if linked_shipment:
        # The database foreign key will prevent deletion if shipments reference it.
        pass

    db.delete(region)
    db.commit()

    return {"message": "Region deleted successfully."}
