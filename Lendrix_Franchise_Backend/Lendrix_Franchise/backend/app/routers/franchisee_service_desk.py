"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    ServiceTickets,
)
from app.services.read_only import list_endpoint, detail_endpoint
from app.services.crud import register_franchise_crud
router = APIRouter(prefix="/api/v1/franchisee/service-desk", tags=["Franchisee Service Desk"])

router.add_api_route('/tickets', list_endpoint(ServiceTickets), methods=["GET"], name="franchisee_service_desk_8")
router.add_api_route('/tickets/{record_id}', detail_endpoint(ServiceTickets), methods=["GET"], name="franchisee_service_desk_9")



register_franchise_crud(router, ServiceTickets, "franchisee_ticket", path_base="/tickets")

