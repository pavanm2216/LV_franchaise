"""PostgreSQL session setup with an explicit, environment-controlled safety mode.

Default is READ-ONLY. Set DB_READ_ONLY=false in backend/.env only when you
intentionally want to run approved write tests against this database.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

BASE_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_FILE)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        f"DATABASE_URL is missing. Copy .env.example to .env and set DATABASE_URL. "
        f"Expected location: {ENV_FILE}"
    )

if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://", "postgresql+psycopg://", 1
    )

DB_READ_ONLY = os.getenv("DB_READ_ONLY", "true").strip().lower() in {
    "1", "true", "yes", "on"
}

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)

@event.listens_for(engine, "connect")
def configure_connection(dbapi_connection, connection_record):
    """Apply the configured safety mode to each new pooled connection."""
    previous_autocommit = dbapi_connection.autocommit
    try:
        dbapi_connection.autocommit = True
        cursor = dbapi_connection.cursor()
        try:
            mode = "on" if DB_READ_ONLY else "off"
            cursor.execute(
                f"SET SESSION default_transaction_read_only = {mode}"
            )
        finally:
            cursor.close()
    finally:
        dbapi_connection.autocommit = previous_autocommit

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
