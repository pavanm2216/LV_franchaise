"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    CommissionStatements,
)
from app.services.read_only import list_endpoint, detail_endpoint, summary_endpoint
router = APIRouter(prefix="/api/v1/franchisee/commissions", tags=["Franchisee Commissions"])

router.add_api_route('/summary', summary_endpoint(CommissionStatements), methods=["GET"], name="franchisee_commissions_8")
router.add_api_route('/statements', list_endpoint(CommissionStatements), methods=["GET"], name="franchisee_commissions_9")
router.add_api_route('/statements/{record_id}', detail_endpoint(CommissionStatements), methods=["GET"], name="franchisee_commissions_10")
router.add_api_route('/payouts', list_endpoint(CommissionStatements), methods=["GET"], name="franchisee_commissions_11")
router.add_api_route('/earnings-breakdown', list_endpoint(CommissionStatements), methods=["GET"], name="franchisee_commissions_12")
