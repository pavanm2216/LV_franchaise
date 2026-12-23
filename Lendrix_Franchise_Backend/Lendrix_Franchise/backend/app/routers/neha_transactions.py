"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    Transactions,
)
from app.services.read_only import list_endpoint, detail_endpoint, summary_endpoint
from app.services.crud import register_franchise_crud
router = APIRouter(prefix="/api/neha/transactions", tags=["Neha Transactions"])

router.add_api_route('', list_endpoint(Transactions), methods=["GET"], name="neha_transactions_8")
router.add_api_route('/{record_id}', detail_endpoint(Transactions), methods=["GET"], name="neha_transactions_9")
router.add_api_route('/summary', summary_endpoint(Transactions), methods=["GET"], name="neha_transactions_10")


register_franchise_crud(router, Transactions, "neha_transaction", allow_delete=False)

