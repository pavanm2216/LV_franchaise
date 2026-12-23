
from datetime import date
from uuid import uuid4, UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.database import Leads, Products
from app.services.read_only import list_endpoint


router = APIRouter(
    prefix="/api/neha/leads",
    tags=["Neha Leads"]
)


# Request schemas
class NehaLeadCreate(BaseModel):
    lead_name: str = Field(..., min_length=2, max_length=250)
    source: str = Field(..., min_length=1, max_length=120)
    lead_date: date
    territory_rule: str = Field(..., min_length=1, max_length=250)
    product_line: str = Field(..., min_length=1, max_length=150)
    status: str = Field(default="New", min_length=1, max_length=80)


class NehaLeadStatusUpdate(BaseModel):
    status: str = Field(..., min_length=1, max_length=80)


# GET - Leads list
router.add_api_route(
    "",
    list_endpoint(Leads),
    methods=["GET"],
    name="neha_leads_9"
)


# GET - Lead options (existing implementation retained for now)
router.add_api_route(
    "/options",
    list_endpoint(Products),
    methods=["GET"],
    name="neha_leads_10"
)


# POST - Create Neha Lead
@router.post("", status_code=201, name="create_neha_lead")
def create_neha_lead(
    payload: NehaLeadCreate,
    franchise_id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    lead = Leads(
        id=uuid4(),
        franchise_id=franchise_id,
        lead_name=payload.lead_name.strip(),
        source=payload.source.strip(),
        lead_date=payload.lead_date,
        territory_rule=payload.territory_rule.strip(),
        product_line=payload.product_line.strip(),
        status=payload.status.strip()
    )

    try:
        db.add(lead)
        db.commit()
        db.refresh(lead)

        return {
            "message": "Neha lead created successfully",
            "item": {
                "id": str(lead.id),
                "franchise_id": str(lead.franchise_id),
                "lead_name": lead.lead_name,
                "source": lead.source,
                "lead_date": lead.lead_date,
                "territory_rule": lead.territory_rule,
                "product_line": lead.product_line,
                "status": lead.status,
                "created_at": lead.created_at
            }
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create lead. Check backend logs."
        )
