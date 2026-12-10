
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session


from apps.database import get_db
from apps.models.customer import Customer
from apps.models.user import User
from apps.schemas.customer import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
)
from apps.dependencies.authorization import require_permission

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("/", response_model=CustomerResponse, status_code=201)
def create_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("customers:write")),
):
    company_id = current_user.company_id

    existing = db.query(Customer).filter(
        Customer.company_id == company_id,
        Customer.email == data.email,
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already exists in your company.",
        )

    customer_data = data.model_dump()
    customer_data.pop("company_id", None)

    customer = Customer(
        **customer_data,
        company_id=company_id,
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


@router.get("/", response_model=list[CustomerResponse])
def get_customers(
    search: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    query = db.query(Customer).filter(
        Customer.company_id == current_user.company_id,
        Customer.status == "Active",
    )

    if search:
        query = query.filter(
            Customer.customer_name.ilike(f"%{search}%")
            | Customer.email.ilike(f"%{search}%")
            | Customer.company_name.ilike(f"%{search}%")
        )

    return query.order_by(
        Customer.customer_id
    ).offset(
        (page - 1) * limit
    ).limit(limit).all()


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("operations:read")),
):
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id,
        Customer.company_id == current_user.company_id,
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found.",
        )

    return customer


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("customers:write")),
):
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id,
        Customer.company_id == current_user.company_id,
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found.",
        )

    updates = data.model_dump(exclude_unset=True)
    updates.pop("company_id", None)

    if "email" in updates:
        existing = db.query(Customer).filter(
            Customer.company_id == current_user.company_id,
            Customer.email == updates["email"],
            Customer.customer_id != customer_id,
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Email already exists in your company.",
            )

    for key, value in updates.items():
        setattr(customer, key, value)

    db.commit()
    db.refresh(customer)

    return customer


@router.patch("/{customer_id}/deactivate")
def deactivate_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("customers:write")),
):
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id,
        Customer.company_id == current_user.company_id,
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found.",
        )

    customer.status = "Inactive"
    db.commit()

    return {"message": "Customer deactivated successfully"}
