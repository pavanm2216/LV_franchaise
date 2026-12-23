"""Read-only helpers for the existing production database schema."""
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from fastapi import Depends, HTTPException, Query
from sqlalchemy import inspect
from sqlalchemy.orm import Session

from app.db.session import get_db


def serialize(value):
    if isinstance(value, dict):
        return {k: serialize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [serialize(v) for v in value]
    if isinstance(value, (UUID, datetime, date, Decimal)):
        return str(value)
    return value


def scoped_query(db: Session, model, franchise_id: UUID):
    query = db.query(model)
    columns = model.__table__.columns
    if "franchise_id" in columns:
        query = query.filter(model.franchise_id == franchise_id)
    elif model.__tablename__ == "FRANCHISES":
        query = query.filter(model.id == franchise_id)
    else:
        # Global catalogue/reference tables are read-only and have no franchise key.
        pass
    return query


def row_dict(row):
    return serialize({column.name: getattr(row, column.name) for column in row.__table__.columns})


def list_rows(db: Session, model, franchise_id: UUID, skip: int = 0, limit: int = 50):
    query = scoped_query(db, model, franchise_id)
    total = query.count()
    rows = query.offset(skip).limit(limit).all()
    return {"franchise_id": str(franchise_id), "total": total, "skip": skip,
            "limit": limit, "items": [row_dict(row) for row in rows]}


def detail_row(db: Session, model, record_id: UUID, franchise_id: UUID):
    row = scoped_query(db, model, franchise_id).filter(model.id == record_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Record not found for this franchise")
    return row_dict(row)


def list_endpoint(model):
    def endpoint(
        franchise_id: UUID = Query(..., description="Existing FRANCHISES.id"),
        skip: int = Query(0, ge=0),
        limit: int = Query(50, ge=1, le=200),
        db: Session = Depends(get_db),
    ):
        return list_rows(db, model, franchise_id, skip, limit)
    return endpoint


def detail_endpoint(model):
    def endpoint(
        record_id: UUID,
        franchise_id: UUID = Query(..., description="Existing FRANCHISES.id"),
        db: Session = Depends(get_db),
    ):
        return detail_row(db, model, record_id, franchise_id)
    return endpoint


def summary_endpoint(model):
    def endpoint(
        franchise_id: UUID = Query(..., description="Existing FRANCHISES.id"),
        db: Session = Depends(get_db),
    ):
        query = scoped_query(db, model, franchise_id)
        return {"franchise_id": str(franchise_id), "total": query.count()}
    return endpoint


def read_only_write_disabled():
    raise HTTPException(
        status_code=405,
        detail="This endpoint is disabled: production database access is configured as read-only."
    )
