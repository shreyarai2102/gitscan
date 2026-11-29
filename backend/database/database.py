import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# Resolve backend/.env regardless of the process working directory.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _build_mysql_url() -> str:
    """Build the legacy MySQL URL from individual DB_* variables."""

    user = quote_plus(os.getenv("DB_USER", "root"))
    password = quote_plus(os.getenv("DB_PASSWORD", ""))
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    name = os.getenv("DB_NAME", "gitscan")

    return (
        f"mysql+pymysql://{user}:{password}"
        f"@{host}:{port}/{name}?charset=utf8mb4"
    )


def normalize_database_url(url: str) -> str:
    """
    Select the installed SQLAlchemy driver for provider URLs.

    Supabase, Neon and other providers hand out ``postgres://`` or
    ``postgresql://`` URLs, which SQLAlchemy would route to psycopg2.
    The image ships psycopg 3 instead.
    """

    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]

    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]

    return url


def get_database_url() -> str:
    """
    Prefer DATABASE_URL and fall back to the legacy DB_* MySQL settings.
    """

    configured = os.getenv("DATABASE_URL", "").strip()

    if configured:
        return normalize_database_url(configured)

    return _build_mysql_url()


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _engine_options(url: str) -> dict:
    options = {
        "echo": os.getenv("SQL_ECHO", "false").strip().lower()
        in {"1", "true", "yes", "on"},
        "pool_pre_ping": True,
    }

    if url.startswith("sqlite"):
        # SQLite does not accept pool sizing for every pool implementation.
        options["connect_args"] = {"check_same_thread": False}
        return options

    options["pool_size"] = _env_int("DB_POOL_SIZE", 5)
    options["max_overflow"] = _env_int("DB_MAX_OVERFLOW", 5)
    options["pool_recycle"] = _env_int("DB_POOL_RECYCLE", 1800)

    return options


DATABASE_URL = get_database_url()

engine = create_engine(
    DATABASE_URL,
    **_engine_options(DATABASE_URL)
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
