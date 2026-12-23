"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    Customers,
)
from app.services.read_only import list_endpoint, detail_endpoint
from app.services.crud import register_franchise_crud
router = APIRouter(prefix="/api/neha/customers", tags=["Neha Customers"])

router.add_api_route('', list_endpoint(Customers), methods=["GET"], name="neha_customers_8")
router.add_api_route('/{record_id}', detail_endpoint(Customers), methods=["GET"], name="neha_customers_9")




register_franchise_crud(router, Customers, "neha_customer")

