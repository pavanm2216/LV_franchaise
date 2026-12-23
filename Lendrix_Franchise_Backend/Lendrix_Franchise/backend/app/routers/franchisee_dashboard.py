"""Franchise overview metrics derived only from existing production tables."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.database import (
    Franchises, Leads, Customers, Transactions, CommissionStatements,
    TrainingProgress, ServiceTickets,
)

router = APIRouter(prefix="/api/v1/franchisee/dashboard", tags=["Franchisee Dashboard"])

@router.get("/overview")
def overview(franchise_id: UUID = Query(...), db: Session = Depends(get_db)):
    franchise = db.query(Franchises).filter(Franchises.id == franchise_id).first()
    if franchise is None:
        raise HTTPException(status_code=404, detail="Franchise not found")
    counts = {
        "leads": db.query(Leads).filter(Leads.franchise_id == franchise_id).count(),
        "customers": db.query(Customers).filter(Customers.franchise_id == franchise_id).count(),
        "transactions": db.query(Transactions).filter(Transactions.franchise_id == franchise_id).count(),
        "commission_statements": db.query(CommissionStatements).filter(CommissionStatements.franchise_id == franchise_id).count(),
        "training_progress": db.query(TrainingProgress).filter(TrainingProgress.franchise_id == franchise_id).count(),
        "service_tickets": db.query(ServiceTickets).filter(ServiceTickets.franchise_id == franchise_id).count(),
    }
    statements = db.query(CommissionStatements).filter(
        CommissionStatements.franchise_id == franchise_id
    ).all()
    net_commission = sum((row.final_payable_amount or 0) for row in statements)
    licences = franchise.licences or []
    if isinstance(licences, dict):
        licences = [licences]
    return {
        "franchise_id": str(franchise_id),
        "profile": {
            "id": str(franchise.id),
            "franchisee_code": franchise.franchisee_code,
            "name": franchise.name,
            "business_name": franchise.business_name,
            "city": franchise.city,
            "region": franchise.region,
            "tier_id": str(franchise.tier_id),
            "onboarding_status": franchise.onboarding_status,
            "certification_status": franchise.certification_status,
            "platform_activation_status": franchise.platform_activation_status,
            "suspension_status": franchise.suspension_status,
            "bank_verified": franchise.bank_verified,
        },
        "counts": counts,
        "net_commission": str(net_commission),
        "licences": licences if isinstance(licences, list) else [],
        "data_status": {
            "leads": "available",
            "customers": "available",
            "transactions": "available",
            "commissions": "available",
            "training": "available",
            "service_tickets": "available",
            "licences": "stored_in_franchises_jsonb",
        },
    }
