
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.database import (
    Products,
    Transactions,
    Customers,
    Franchises,
)
from app.services.read_only import list_endpoint


router = APIRouter(
    prefix="/api/v1/franchisee/products",
    tags=["Franchisee Products"]
)


# Request schema
class ProductOrderCreate(BaseModel):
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


# GET - Products
router.add_api_route(
    "",
    list_endpoint(Products),
    methods=["GET"],
    name="franchisee_products_9"
)


# GET - Product Options
router.add_api_route(
    "/options",
    list_endpoint(Products),
    methods=["GET"],
    name="franchisee_products_10"
)


# GET - Product Eligibility
def check_product_eligibility(
    record_id: UUID,
    franchise_id: UUID = Query(...),
    customer_id: UUID = Query(...),
    db: Session = Depends(get_db),
):
    product = db.query(Products).filter(
        Products.id == record_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    customer = db.query(Customers).filter(
        Customers.id == customer_id,
        Customers.franchise_id == franchise_id,
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found for this franchise"
        )

    franchise = db.query(Franchises).filter(
        Franchises.id == franchise_id
    ).first()

    licence_rows = []

    if franchise and franchise.licences:
        licence_rows = (
            franchise.licences
            if isinstance(franchise.licences, list)
            else [franchise.licences]
            if isinstance(franchise.licences, dict)
            else []
        )

    matching_licences = [
        item for item in licence_rows
        if str(item.get("product_category", "")).strip().upper()
        == str(product.category).strip().upper()
    ]

    licence_ok = any(
        str(item.get("verification_status", "")).strip().upper()
        == "VERIFIED"
        and (
            not item.get("expiry_date")
            or date.fromisoformat(
                str(item["expiry_date"])[:10]
            ) >= date.today()
        )
        for item in matching_licences
    )

    customer_kyc_ok = (
        (customer.kyc_status or "").strip().upper()
        == "VERIFIED"
    )

    reasons = []

    if not licence_ok:
        reasons.append(
            "No valid verified licence for this product category"
        )

    if not customer_kyc_ok:
        reasons.append(
            "Customer KYC is not verified"
        )

    return {
        "product_id": str(product.id),
        "product_name": product.name,
        "product_category": product.category,
        "customer_id": str(customer.id),
        "customer_name": customer.full_name,
        "licence_verified": licence_ok,
        "customer_kyc_verified": customer_kyc_ok,
        "eligible": licence_ok and customer_kyc_ok,
        "reasons": reasons,
    }


router.add_api_route(
    "/{record_id}/eligibility",
    check_product_eligibility,
    methods=["GET"],
    name="product_eligibility"
)


# GET - Orders
router.add_api_route(
    "/orders",
    list_endpoint(Transactions),
    methods=["GET"],
    name="franchisee_products_12"
)


# POST - Submit Product Order
@router.post(
    "/orders",
    status_code=201,
    name="submit_franchisee_product_order"
)
def submit_product_order(
    payload: ProductOrderCreate,
    franchise_id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    franchise = db.query(Franchises).filter(
        Franchises.id == franchise_id
    ).first()

    if franchise is None:
        raise HTTPException(
            status_code=404,
            detail="Franchise not found"
        )

    product = db.query(Products).filter(
        Products.id == payload.product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if payload.customer_id is not None:
        customer = db.query(Customers).filter(
            Customers.id == payload.customer_id,
            Customers.franchise_id == franchise_id
        ).first()

        if customer is None:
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
            "message": "Product order submitted successfully",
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
                "commission_accrued": str(
                    order.commission_accrued
                ),
                "created_at": order.created_at
            }
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Database constraint error while submitting product order"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to submit product order. Check backend logs."
        )
