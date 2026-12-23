"""Schema-aware CRUD helpers for franchise-owned operational tables."""
from uuid import uuid4
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from fastapi import Depends, HTTPException, Query, status
from pydantic import create_model, ConfigDict, Field
from sqlalchemy.orm import Session
from sqlalchemy import inspect
from app.db.session import get_db, DB_READ_ONLY
from app.models.database import Franchises

def _ensure_write():
    if DB_READ_ONLY:
        raise HTTPException(status_code=403, detail="Writes blocked: set DB_READ_ONLY=false in backend/.env and restart.")

def _ensure_franchise(db: Session, franchise_id):
    if db.query(Franchises).filter(Franchises.id == franchise_id).first() is None:
        raise HTTPException(status_code=404, detail="Franchise not found")

def _py_type(col):
    t = col.type
    if hasattr(t, "python_type"):
        try: return t.python_type
        except Exception: pass
    return Any

def build_payload_model(model, name: str, *, create: bool):
    fields = {}
    for col in model.__table__.columns:
        if col.primary_key or col.name == "created_at" or col.name == "updated_at":
            continue
        if col.name == "franchise_id":
            typ = _py_type(col)
            fields[col.name] = (typ, ...)
            continue
        typ = _py_type(col)
        required = create and not col.nullable and col.server_default is None and col.default is None
        fields[col.name] = (typ, ... if required else None)
    return create_model(name, __config=ConfigDict(extra="forbid"), **fields)

def register_franchise_crud(router, model, slug: str, *, allow_delete: bool = True, path_base: str = ""):
    """Register POST/PUT/PATCH/DELETE on a model with id + franchise_id."""
    if "franchise_id" not in model.__table__.columns or "id" not in model.__table__.columns:
        raise ValueError(f"{model.__name__} is not a simple franchise-scoped entity")
    Create = build_payload_model(model, f"{model.__name__}Create", create=True)
    Update = build_payload_model(model, f"{model.__name__}Update", create=False)

    def create(payload: Create, db: Session = Depends(get_db)):
        _ensure_write()
        data = payload.model_dump(exclude_unset=True)
        _ensure_franchise(db, data["franchise_id"])
        row = model(id=uuid4(), **data)
        try:
            db.add(row); db.commit(); db.refresh(row)
            return _serialize(row)
        except Exception:
            db.rollback(); raise

    def replace(record_id, payload: Create, db: Session = Depends(get_db)):
        _ensure_write()
        data = payload.model_dump(exclude_unset=True)
        _ensure_franchise(db, data["franchise_id"])
        row = db.query(model).filter(model.id == record_id, model.franchise_id == data["franchise_id"]).first()
        if row is None: raise HTTPException(404, f"{slug} not found for this franchise")
        for k,v in data.items():
            if k != "franchise_id": setattr(row,k,v)
        try:
            db.commit(); db.refresh(row); return _serialize(row)
        except Exception:
            db.rollback(); raise

    def patch(record_id, payload: Update, franchise_id, db: Session = Depends(get_db)):
        _ensure_write()
        row = db.query(model).filter(model.id == record_id, model.franchise_id == franchise_id).first()
        if row is None: raise HTTPException(404, f"{slug} not found for this franchise")
        changes = payload.model_dump(exclude_unset=True, exclude_none=True)
        if not changes: raise HTTPException(422, "Provide at least one non-null field to update")
        for k,v in changes.items():
            if k != "franchise_id": setattr(row,k,v)
        try:
            db.commit(); db.refresh(row); return _serialize(row)
        except Exception:
            db.rollback(); raise

    def delete(record_id, franchise_id, db: Session = Depends(get_db)):
        _ensure_write()
        row = db.query(model).filter(model.id == record_id, model.franchise_id == franchise_id).first()
        if row is None: raise HTTPException(404, f"{slug} not found for this franchise")
        try:
            db.delete(row); db.commit()
            return {"message": f"{slug} deleted", "id": str(record_id)}
        except Exception as exc:
            db.rollback()
            raise HTTPException(409, detail=f"Delete blocked by database relationships: {str(exc)}")

    router.add_api_route(path_base, create, methods=["POST"], status_code=status.HTTP_201_CREATED, name=f"{slug}_create")
    router.add_api_route(path_base + "/{record_id}", replace, methods=["PUT"], name=f"{slug}_replace")
    router.add_api_route(path_base + "/{record_id}", patch, methods=["PATCH"], name=f"{slug}_update")
    if allow_delete:
        router.add_api_route(path_base + "/{record_id}", delete, methods=["DELETE"], name=f"{slug}_delete")

def _serialize(row):
    from app.services.read_only import row_dict
    return row_dict(row)
