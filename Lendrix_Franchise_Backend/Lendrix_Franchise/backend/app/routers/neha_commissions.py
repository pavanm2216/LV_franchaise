"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    CommissionStatements,
)
from app.services.read_only import list_endpoint, detail_endpoint, summary_endpoint
router = APIRouter(prefix="/api/neha/commissions", tags=["Neha Commissions"])

router.add_api_route('', list_endpoint(CommissionStatements), methods=["GET"], name="neha_commissions_8")
router.add_api_route('/summary', summary_endpoint(CommissionStatements), methods=["GET"], name="neha_commissions_9")
router.add_api_route('/{record_id}', detail_endpoint(CommissionStatements), methods=["GET"], name="neha_commissions_10")
router.add_api_route('/payout-history', list_endpoint(CommissionStatements), methods=["GET"], name="neha_commissions_11")
