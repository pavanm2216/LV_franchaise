
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.models.database import Franchises, Users
from app.services.read_only import list_endpoint


router = APIRouter(
    prefix="/api/v1/franchisee/profile",
    tags=["Franchisee Profile"]
)


# -----------------------------
# REQUEST SCHEMAS
# -----------------------------

class ProfileContactUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=250)
    email: str | None = Field(default=None, min_length=5, max_length=250)

    class Config:
        extra = "forbid"


# -----------------------------
# GET FRANCHISE PROFILE
# -----------------------------

router.add_api_route(
    "",
    list_endpoint(Franchises),
    methods=["GET"],
    name="franchisee_profile"
)


# -----------------------------
# PATCH PROFILE CONTACT
# -----------------------------

@router.patch("/contact")
def update_profile_contact(
    franchise_id: UUID = Query(...),
    user_id: UUID = Query(...),
    payload: ProfileContactUpdate = ...,
    db: Session = Depends(get_db)
):
    franchise = db.query(Franchises).filter(
        Franchises.id == franchise_id
    ).first()

    if not franchise:
        raise HTTPException(
            status_code=404,
            detail="Franchise not found"
        )

    user = db.query(Users).filter(
        Users.id == user_id,
        Users.franchise_id == franchise_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Linked franchise user not found"
        )

    updates = payload.dict(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="Provide name or email to update"
        )

    for field, value in updates.items():
        if value is None:
            continue

        value = value.strip()

        if not value:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be empty"
            )

        setattr(user, field, value)

    try:
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Update conflicts with an existing database record"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Profile contact update failed"
        )

    return {
        "message": "Profile contact updated successfully",
        "franchise_id": str(franchise_id),
        "user": {
            "id": str(user.id),
            "name": user.name,
            "email": user.email
        }
    }


# -----------------------------
# DELETE FRANCHISE STAFF
# -----------------------------

@router.delete("/staff/{staff_id}")
def delete_franchise_staff(
    staff_id: UUID,
    franchise_id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    franchise = db.query(Franchises).filter(
        Franchises.id == franchise_id
    ).first()

    if not franchise:
        raise HTTPException(
            status_code=404,
            detail="Franchise not found"
        )

    staff = db.query(Users).filter(
        Users.id == staff_id,
        Users.franchise_id == franchise_id
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff record not found for this franchise"
        )

    try:
        db.delete(staff)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Staff cannot be deleted because related database records exist"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Staff deletion failed"
        )

    return {
        "message": "Staff deleted successfully",
        "staff_id": str(staff_id),
        "franchise_id": str(franchise_id)
    }
