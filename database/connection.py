
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import declarative_base, sessionmaker

from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()


def _resolve_database_url() -> str:
    # Prefer an explicit SQL database URL (PostgreSQL/MySQL/SQLite/etc.).
    configured_url = os.getenv("DATABASE_URL", "").strip()
    if configured_url:
        # Render supplies postgres:// or postgresql:// URLs. Use psycopg 3
        # explicitly so SQLAlchemy does not look for the psycopg2 driver.
        if configured_url.startswith("postgres://"):
            configured_url = configured_url.replace("postgres://", "postgresql+psycopg://", 1)
        elif configured_url.startswith("postgresql://"):
            configured_url = configured_url.replace("postgresql://", "postgresql+psycopg://", 1)
        return configured_url

    # Default to a local SQLite database for zero-config development.
    database_path = Path(
        os.getenv("SQLITE_DB_PATH", str(Path(__file__).resolve().parent / "civil_evaluator.db"))
    ).expanduser().resolve()
    database_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{database_path.as_posix()}"


DATABASE_URL = _resolve_database_url()
_url = make_url(DATABASE_URL)
_is_sqlite = _url.get_backend_name() == "sqlite"

# Create database engine
engine_kwargs = {
    "echo": os.getenv("SQL_ECHO", "false").strip().lower() == "true",
    "pool_pre_ping": True,
}
if _is_sqlite:
    # Needed for SQLite when used with FastAPI/SQLAlchemy in threaded contexts.
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, **engine_kwargs)


if _is_sqlite:
    @event.listens_for(engine, "connect")
    def enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all database models
Base = declarative_base()
