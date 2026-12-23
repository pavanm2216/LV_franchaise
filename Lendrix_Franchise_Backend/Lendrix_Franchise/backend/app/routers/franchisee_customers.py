"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    Customers,
)
from app.services.read_only import list_endpoint, detail_endpoint
from app.services.crud import register_franchise_crud
router = APIRouter(prefix="/api/v1/franchisee/customers", tags=["Franchisee Customers"])

router.add_api_route('', list_endpoint(Customers), methods=["GET"], name="franchisee_customers_8")
router.add_api_route('/{record_id}', detail_endpoint(Customers), methods=["GET"], name="franchisee_customers_9")






register_franchise_crud(router, Customers, "franchisee_customer")


from uuid import UUID
from pydantic import BaseModel, ConfigDict
from fastapi import Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db, DB_READ_ONLY
from app.models.database import Franchises

class CustomerKycPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kyc_status: str | None = None
    risk_profile: str | None = None

class CustomerProfilePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str | None = None
    protected_ref: str | None = None
    pan_masked: str | None = None
    pipeline_stage: str | None = None

class CustomerConsentPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    consent_captured: bool | None = None
    consent_sms: bool | None = None
    consent_email: bool | None = None
    consent_whatsapp: bool | None = None

def _patch_customer(customer_id: UUID, franchise_id: UUID, payload, db: Session):
    if DB_READ_ONLY:
        raise HTTPException(403, "Writes blocked: set DB_READ_ONLY=false in backend/.env and restart.")
    row = db.query(Customers).filter(Customers.id == customer_id, Customers.franchise_id == franchise_id).first()
    if row is None:
        raise HTTPException(404, "Customer not found for this franchise")
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        raise HTTPException(422, "Provide at least one field to update")
    for key, value in changes.items():
        setattr(row, key, value)
    try:
        db.commit(); db.refresh(row)
        from app.services.read_only import row_dict
        return row_dict(row)
    except Exception:
        db.rollback(); raise

@router.patch("/{customer_id}/kyc", name="update_customer_kyc")
def update_customer_kyc(customer_id: UUID, payload: CustomerKycPatch,
                        franchise_id: UUID = Query(...), db: Session = Depends(get_db)):
    return _patch_customer(customer_id, franchise_id, payload, db)

@router.patch("/{customer_id}/profile", name="update_customer_profile")
def update_customer_profile(customer_id: UUID, payload: CustomerProfilePatch,
                             franchise_id: UUID = Query(...), db: Session = Depends(get_db)):
    return _patch_customer(customer_id, franchise_id, payload, db)

@router.patch("/{customer_id}/consent", name="update_customer_consent")
def update_customer_consent(customer_id: UUID, payload: CustomerConsentPatch,
                             franchise_id: UUID = Query(...), db: Session = Depends(get_db)):
    return _patch_customer(customer_id, franchise_id, payload, db)
