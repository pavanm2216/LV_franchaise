"""Franchisee Leads CRUD endpoints backed by public.LEADS.

Writes are blocked while DB_READ_ONLY=true (the default). All records are
scoped to a real FRANCHISES.id. Never use demo IDs that are not in PostgreSQL.
"""
from datetime import date
from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.db.session import DB_READ_ONLY, get_db
from app.models.database import Franchises, Leads, Products
from app.services.read_only import list_endpoint, detail_endpoint, row_dict

router = APIRouter(
    prefix="/api/v1/franchisee/leads",
    tags=["Franchisee Leads"],
)

class LeadCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    franchise_id: UUID
    lead_name: str = Field(min_length=2, max_length=250)
    source: str = Field(min_length=1, max_length=120)
    lead_date: date
    territory_rule: str = Field(min_length=1, max_length=250)
    product_line: str = Field(min_length=1, max_length=150)
    status: str = Field(default="New", min_length=1, max_length=80)

class LeadUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lead_name: Optional[str] = Field(default=None, min_length=2, max_length=250)
    source: Optional[str] = Field(default=None, min_length=1, max_length=120)
    lead_date: Optional[date] = None
    territory_rule: Optional[str] = Field(default=None, min_length=1, max_length=250)
    product_line: Optional[str] = Field(default=None, min_length=1, max_length=150)
    status: Optional[str] = Field(default=None, min_length=1, max_length=80)

def ensure_writable():
    if DB_READ_ONLY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Database is in read-only safety mode. Set DB_READ_ONLY=false "
                "in backend/.env only after confirming backup and write approval, "
                "then restart the API."
            ),
        )

def ensure_franchise_exists(db: Session, franchise_id: UUID):
    franchise = db.query(Franchises).filter(Franchises.id == franchise_id).first()
    if franchise is None:
        raise HTTPException(status_code=404, detail="Franchise not found")
    return franchise

@router.get("", name="franchisee_leads_list")
def get_leads(
    franchise_id: UUID = Query(..., description="Existing FRANCHISES.id"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return list_endpoint(Leads)(franchise_id, skip, limit, db)

@router.get("/options", name="franchisee_leads_options")
def get_lead_options(
    franchise_id: UUID = Query(..., description="Existing FRANCHISES.id"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return list_endpoint(Products)(franchise_id, skip, limit, db)

@router.get("/{record_id}", name="franchisee_lead_detail")
def get_lead(
    record_id: UUID,
    franchise_id: UUID = Query(..., description="Existing FRANCHISES.id"),
    db: Session = Depends(get_db),
):
    return detail_endpoint(Leads)(record_id, franchise_id, db)

@router.post("", status_code=status.HTTP_201_CREATED, name="create_franchisee_lead")
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    ensure_writable()
    ensure_franchise_exists(db, payload.franchise_id)
    lead = Leads(
        id=uuid4(),
        franchise_id=payload.franchise_id,
        lead_name=payload.lead_name,
        source=payload.source,
        lead_date=payload.lead_date,
        territory_rule=payload.territory_rule,
        product_line=payload.product_line,
        status=payload.status,
    )
    try:
        db.add(lead)
        db.commit()
        db.refresh(lead)
        return row_dict(lead)
    except Exception:
        db.rollback()
        raise

@router.put("/{lead_id}", name="replace_franchisee_lead")
def replace_lead(
    lead_id: UUID,
    payload: LeadCreate,
    db: Session = Depends(get_db),
):
    ensure_writable()
    ensure_franchise_exists(db, payload.franchise_id)
    lead = (
        db.query(Leads)
        .filter(Leads.id == lead_id, Leads.franchise_id == payload.franchise_id)
        .first()
    )
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found for this franchise")
    for field, value in payload.model_dump().items():
        if field != "franchise_id":
            setattr(lead, field, value)
    try:
        db.commit()
        db.refresh(lead)
        return row_dict(lead)
    except Exception:
        db.rollback()
        raise

@router.patch("/{lead_id}", name="update_franchisee_lead")
def update_lead(
    lead_id: UUID,
    payload: LeadUpdate,
    franchise_id: UUID = Query(..., description="Existing FRANCHISES.id"),
    db: Session = Depends(get_db),
):
    ensure_writable()
    lead = (
        db.query(Leads)
        .filter(Leads.id == lead_id, Leads.franchise_id == franchise_id)
        .first()
    )
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found for this franchise")
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Provide at least one field to update")
    for field, value in changes.items():
        setattr(lead, field, value)
    try:
        db.commit()
        db.refresh(lead)
        return row_dict(lead)
    except Exception:
        db.rollback()
        raise

@router.delete("/{lead_id}", name="delete_franchisee_lead")
def delete_lead(
    lead_id: UUID,
    franchise_id: UUID = Query(..., description="Existing FRANCHISES.id"),
    db: Session = Depends(get_db),
):
    ensure_writable()
    lead = (
        db.query(Leads)
        .filter(Leads.id == lead_id, Leads.franchise_id == franchise_id)
        .first()
    )
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found for this franchise")
    try:
        deleted_id = str(lead.id)
        db.delete(lead)
        db.commit()
        return {"message": "Lead deleted", "lead_id": deleted_id}
    except Exception:
        db.rollback()
        raise
