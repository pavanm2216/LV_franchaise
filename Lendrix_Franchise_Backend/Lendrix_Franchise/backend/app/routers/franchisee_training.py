"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    TrainingProgress,
)
from app.services.read_only import list_endpoint, detail_endpoint, summary_endpoint
from app.services.crud import register_franchise_crud
router = APIRouter(prefix="/api/v1/franchisee/training", tags=["Franchisee Training"])

router.add_api_route('', list_endpoint(TrainingProgress), methods=["GET"], name="franchisee_training_8")
router.add_api_route('/summary', summary_endpoint(TrainingProgress), methods=["GET"], name="franchisee_training_9")
router.add_api_route('/{record_id}', detail_endpoint(TrainingProgress), methods=["GET"], name="franchisee_training_10")
router.add_api_route('/certifications', list_endpoint(TrainingProgress), methods=["GET"], name="franchisee_training_11")


register_franchise_crud(router, TrainingProgress, "franchisee_training_progress", allow_delete=False)

