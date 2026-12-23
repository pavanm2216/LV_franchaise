"""Read-only compliance endpoints backed by FRANCHISES.licences JSONB.
No separate licence table is required in the current production schema."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.database import Franchises

router = APIRouter(prefix="/api/v1/franchisee/compliance", tags=["Franchisee Compliance"])

def _items(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    return []

@router.get("/licences")
def list_licences(
    franchise_id: UUID = Query(...),
    db: Session = Depends(get_db),
):
    franchise = db.query(Franchises).filter(Franchises.id == franchise_id).first()
    if franchise is None:
        raise HTTPException(status_code=404, detail="Franchise not found")
    items = _items(franchise.licences)
    return {"franchise_id": str(franchise_id), "total": len(items), "items": items}

