
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.models.database import (
    MarketingAssets,
    MarketingAcknowledgements,
    Franchises,
)
from app.services.read_only import list_endpoint, detail_endpoint


router = APIRouter(
    prefix="/api/neha/marketing",
    tags=["Neha Marketing"]
)


# GET - Marketing Assets
router.add_api_route(
    "",
    list_endpoint(MarketingAssets),
    methods=["GET"],
    name="neha_marketing_8"
)


# GET - Marketing Asset Detail
router.add_api_route(
    "/{record_id}",
    detail_endpoint(MarketingAssets),
    methods=["GET"],
    name="neha_marketing_9"
)


# POST - Acknowledge Marketing Asset
@router.post(
    "/{asset_id}/acknowledge",
    status_code=201,
    name="acknowledge_neha_marketing_asset"
)
def acknowledge_neha_marketing_asset(
    asset_id: UUID,
    franchise_id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    asset = db.query(MarketingAssets).filter(
        MarketingAssets.id == asset_id
    ).first()

    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Marketing asset not found"
        )

    franchise = db.query(Franchises).filter(
        Franchises.id == franchise_id
    ).first()

    if not franchise:
        raise HTTPException(
            status_code=404,
            detail="Franchise not found"
        )

    existing = db.query(MarketingAcknowledgements).filter(
        MarketingAcknowledgements.marketing_asset_id == asset_id,
        MarketingAcknowledgements.franchise_id == franchise_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This marketing asset is already acknowledged by this franchise"
        )

    acknowledgement = MarketingAcknowledgements(
        marketing_asset_id=asset_id,
        franchise_id=franchise_id
    )

    try:
        db.add(acknowledgement)
        db.commit()
        db.refresh(acknowledgement)

        return {
            "message": "Marketing asset acknowledged successfully",
            "marketing_asset_id": str(acknowledgement.marketing_asset_id),
            "franchise_id": str(acknowledgement.franchise_id),
            "acknowledged_at": acknowledgement.acknowledged_at
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Acknowledgement already exists or violates a database constraint"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to acknowledge marketing asset. Check backend logs."
        )
