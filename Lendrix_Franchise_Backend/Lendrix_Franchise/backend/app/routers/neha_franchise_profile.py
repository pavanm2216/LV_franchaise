"""Neha franchise profile endpoints backed by existing FRANCHISES columns."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.database import Franchises
from app.services.read_only import list_endpoint

router = APIRouter(prefix="/api/v1/neha/franchise-profile", tags=["Neha Franchise Profile"])

router.add_api_route("", list_endpoint(Franchises), methods=["GET"], name="neha_franchise_profile")

@router.get("/agreement")
def agreement(
    franchise_id: UUID = Query(...),
    db: Session = Depends(get_db),
):
    row = db.query(Franchises).filter(Franchises.id == franchise_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Franchise not found")
    value = row.agreements or []
    items = value if isinstance(value, list) else ([value] if isinstance(value, dict) else [])
    return {"franchise_id": str(franchise_id), "total": len(items), "items": items}

router.add_api_route("/bank-details", list_endpoint(Franchises), methods=["GET"], name="neha_bank_details")
router.add_api_route("/suspension-exit", list_endpoint(Franchises), methods=["GET"], name="neha_suspension_exit")
