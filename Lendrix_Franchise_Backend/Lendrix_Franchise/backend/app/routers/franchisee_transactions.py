"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    Transactions,
)
from app.services.read_only import list_endpoint, detail_endpoint
from app.services.crud import register_franchise_crud
router = APIRouter(prefix="/api/v1/franchisee/transactions", tags=["Franchisee Transactions"])

router.add_api_route('', list_endpoint(Transactions), methods=["GET"], name="franchisee_transactions_8")
router.add_api_route('/{record_id}', detail_endpoint(Transactions), methods=["GET"], name="franchisee_transactions_9")



register_franchise_crud(router, Transactions, "franchisee_transaction", allow_delete=False)

