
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
    prefix="/api/v1/franchisee/marketing",
    tags=["Franchisee Marketing"]
)


# GET - Marketing Assets
router.add_api_route(
    "/assets",
    list_endpoint(MarketingAssets),
    methods=["GET"],
    name="franchisee_marketing_8"
)


# GET - Marketing Asset Detail
router.add_api_route(
    "/assets/{record_id}",
    detail_endpoint(MarketingAssets),
    methods=["GET"],
    name="franchisee_marketing_9"
)


# POST - Acknowledge Marketing Asset
@router.post(
    "/assets/{asset_id}/acknowledge",
    status_code=201,
    name="acknowledge_marketing_asset"
)
def acknowledge_marketing_asset(
    asset_id: UUID,
    franchise_id: UUID = Query(...),
    db: Session = Depends(get_db)
):
    asset = db.query(MarketingAssets).filter(
        MarketingAssets.id == asset_id
    ).first()

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Marketing asset not found"
        )

    franchise = db.query(Franchises).filter(
        Franchises.id == franchise_id
    ).first()

    if franchise is None:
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
            detail="Marketing asset already acknowledged"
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
            "marketing_asset_id": str(
                acknowledgement.marketing_asset_id
            ),
            "franchise_id": str(
                acknowledgement.franchise_id
            ),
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
            detail="Unable to acknowledge marketing asset"
        )
