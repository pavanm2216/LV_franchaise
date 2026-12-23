"""Read-only routes backed by verified production tables."""
from fastapi import APIRouter
from app.models.database import (
    TrainingProgress,
)
from app.services.read_only import list_endpoint, detail_endpoint, summary_endpoint
from app.services.crud import register_franchise_crud
router = APIRouter(prefix="/api/v1/neha/training", tags=["Neha Training"])

router.add_api_route('', list_endpoint(TrainingProgress), methods=["GET"], name="neha_training_8")
router.add_api_route('/summary', summary_endpoint(TrainingProgress), methods=["GET"], name="neha_training_9")
router.add_api_route('/{record_id}', detail_endpoint(TrainingProgress), methods=["GET"], name="neha_training_10")


register_franchise_crud(router, TrainingProgress, "neha_training_progress", allow_delete=False)

