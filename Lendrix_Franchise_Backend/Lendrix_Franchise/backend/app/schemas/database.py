"""Generic response schemas for read-only database-backed endpoints."""
from typing import Any
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class DatabaseRowsResponse(BaseModel):
    model_config = ConfigDict(extra="allow")
    franchise_id: UUID
    total: int
    skip: int = 0
    limit: int = 50
    items: list[dict[str, Any]]

class DatabaseSummaryResponse(BaseModel):
    franchise_id: UUID
    total: int
