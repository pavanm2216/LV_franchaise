from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database.session import engine
from router.company import router as company_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(
    title="Lendrixventech Franchise API",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(company_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}


@app.get("/health/db", tags=["Health"])
async def database_health_check():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT current_database()"))
            database_name = result.scalar_one()
    except (SQLAlchemyError, OSError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to PostgreSQL.",
        ) from exc

    return {"status": "connected", "database": database_name}