
from uuid import UUID, uuid4
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.models.database import Customers, Products, Transactions
from app.services.read_only import list_endpoint


router = APIRouter(
    prefix="/api/neha/products",
    tags=["Neha Products"]
)


class NehaProductOrderCreate(BaseModel):
    product_id: UUID
    amount: Decimal = Field(..., gt=0)
    manufacturer_status: str = Field(..., min_length=1, max_length=150)
    customer_id: Optional[UUID] = None
    workflow_summary: Optional[str] = None
    eligibility_status: str = Field(
        default="Awaiting Verification",
        min_length=1,
        max_length=150
    )


# GET - Product Distribution
router.add_api_route(
    "/distribution",
    list_endpoint(Products),
    methods=["GET"],
    name="neha_products_10"
)


# GET - Customers
router.add_api_route(
    "/customers",
    list_endpoint(Customers),
    methods=["GET"],
    name="neha_products_11"
)


# GET - Orders
router.add_api_route(
    "/orders",
    list_endpoint(Transactions),
    methods=["GET"],
    name="neha_products_12"
)


# POST - Create Product Order
@router.post("/orders", status_code=201, name="create_neha_product_order")
def create_neha_product_order(
    payload: NehaProductOrderCreate,
    franchise_id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    product = db.query(Products).filter(
        Products.id == payload.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if payload.customer_id:
        customer = db.query(Customers).filter(
            Customers.id == payload.customer_id,
            Customers.franchise_id == franchise_id
        ).first()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer not found for this franchise"
            )

    order = Transactions(
        id=uuid4(),
        franchise_id=franchise_id,
        customer_id=payload.customer_id,
        product_id=payload.product_id,
        amount=payload.amount,
        manufacturer_status=payload.manufacturer_status.strip(),
        workflow_summary=payload.workflow_summary,
        eligibility_status=payload.eligibility_status.strip()
    )

    try:
        db.add(order)
        db.commit()
        db.refresh(order)

        return {
            "message": "Neha product order created successfully",
            "item": {
                "id": str(order.id),
                "franchise_id": str(order.franchise_id),
                "customer_id": (
                    str(order.customer_id)
                    if order.customer_id else None
                ),
                "product_id": str(order.product_id),
                "amount": str(order.amount),
                "manufacturer_status": order.manufacturer_status,
                "eligibility_status": order.eligibility_status,
                "workflow_summary": order.workflow_summary,
                "commission_accrued": str(order.commission_accrued),
                "created_at": order.created_at
            }
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Order could not be saved because of a database constraint."
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create product order. Check backend logs."
        )
