"""Staff account and permission reads from USERS; assignments are unsupported by current schema."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.database import Users

router = APIRouter(prefix="/api/v1/staff", tags=["Franchise Staff"])

@router.get("/account")
def staff_account(user_id: UUID = Query(...), db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Staff user not found in USERS")
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "franchise_id": str(user.franchise_id) if user.franchise_id else None,
        "status": user.status,
    }

@router.get("/permissions")
def staff_permissions(user_id: UUID = Query(...), db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Staff user not found in USERS")
    return {
        "user_id": str(user.id),
        "can_act_as_maker": user.can_act_as_maker,
        "can_act_as_checker": user.can_act_as_checker,
        "status": user.status,
    }

def assignments_unavailable():
    raise HTTPException(
        status_code=501,
        detail="The existing 19-table schema has no staff-to-lead/customer assignment relation. Assigned activities cannot be fetched without a supported relation."
    )

router.add_api_route("/assigned-activities/status", assignments_unavailable, methods=["GET"])
router.add_api_route("/assigned-activities", assignments_unavailable, methods=["GET"])
