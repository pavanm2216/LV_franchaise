# Lendrix Franchise CRUD API setup

## Environment
Copy `backend/.env.example` to `backend/.env` and fill:
- `DATABASE_URL`
- `CORS_ORIGINS`
- `DB_READ_ONLY=false` only for a writable development/staging database.

Do not commit or share `.env`. `DB_READ_ONLY=false` only disables the application's safety switch. It does not grant PostgreSQL privileges or override `default_transaction_read_only=on` set by the server/role.

## CRUD endpoints added
All writes use the existing ORM models and tables; no schema migration or table creation is performed.

- Leads: `/api/v1/franchisee/leads` (existing full CRUD)
- Customers: `/api/v1/franchisee/customers` (POST/GET/PUT/PATCH/DELETE); scoped PATCH routes `/ {customer_id}/kyc`, `/profile`, `/consent`
- Neha customer alias: `/api/neha/customers` (same DB table and CRUD)
- Service tickets: `/api/v1/franchisee/service-desk/tickets` CRUD base path; Neha alias `/api/v1/neha/service-desk`
- Transactions: `/api/v1/franchisee/transactions` and `/api/neha/transactions` POST/GET/PUT/PATCH; DELETE intentionally disabled to protect financial history.
- Training progress: `/api/v1/franchisee/training` and `/api/v1/neha/training` POST/GET/PUT/PATCH; DELETE intentionally disabled to preserve certification/audit history.

Every write is scoped by `franchise_id` and verifies that the franchise exists. Create bodies are generated from the actual SQLAlchemy table columns; unknown properties are rejected. For update/delete, pass `franchise_id` as a query parameter.

## Deliberate GET-only endpoints
Dashboard aggregates, product/reference catalogues, commission reports/payout views, compliance licence JSON, and marketing asset catalogue are not generic CRUD resources. They are derived, shared, regulated, or stored as JSONB on FRANCHISES. They must not be given arbitrary CRUD merely to make Swagger show buttons. Marketing acknowledgements can be implemented against MARKETING_ACKNOWLEDGEMENTS separately; no fake activity table is created.

## Run
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit backend/.env
python -m uvicorn app.main:app --reload --port 8000
```
Open `http://127.0.0.1:8000/docs`.

## Verify DB write permission
1. Check `GET /api/health/db`; `transaction_read_only` must be `off`.
2. PostgreSQL role must have INSERT/UPDATE/DELETE privileges on the target tables.
3. Use a non-production test database and disposable records for write tests.
