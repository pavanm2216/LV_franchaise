"""Lendrix Franchise API - PostgreSQL-schema-aligned backend."""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.db.session import engine, DB_READ_ONLY

from app.routers import (
    franchisee_dashboard, franchisee_profile, franchisee_leads,
    franchisee_customers, franchisee_products, franchisee_transactions,
    franchisee_commissions, franchisee_training, franchisee_service_desk,
    franchisee_marketing, franchisee_compliance,
    neha_dashboard, neha_franchise_profile, neha_leads, neha_customers,
    neha_products, neha_transactions, neha_commissions, neha_training,
    neha_service_desk, neha_marketing, neha_compliance,
    staff_account,
)

app = FastAPI(
    title="Lendrix Franchise API",
    description=(
        "API mapped to the existing Lendrix PostgreSQL schema. "
        "Write operations are controlled by DB_READ_ONLY."
    ),
    version="2.0.0",
)

origins = [
    value.strip()
    for value in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if value.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

routers = [
    franchisee_dashboard, franchisee_profile, franchisee_leads,
    franchisee_customers, franchisee_products, franchisee_transactions,
    franchisee_commissions, franchisee_training, franchisee_service_desk,
    franchisee_marketing, franchisee_compliance,
    neha_dashboard, neha_franchise_profile, neha_leads, neha_customers,
    neha_products, neha_transactions, neha_commissions, neha_training,
    neha_service_desk, neha_marketing, neha_compliance,
    staff_account,
]
for module in routers:
    app.include_router(module.router)

@app.get("/", tags=["Health"])
def root():
    return {"message": "Lendrix Franchise API", "version": app.version}

@app.get("/api/health", tags=["Health"])
def health():
    return {"status": "healthy", "mode": "read-only" if DB_READ_ONLY else "read-write"}

@app.get("/api/health/db", tags=["Health"])
def database_health():
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user, current_setting('transaction_read_only')")
        ).fetchone()
    return {
        "status": "connected",
        "database": result[0],
        "database_user": result[1],
        "transaction_read_only": result[2],
    }
