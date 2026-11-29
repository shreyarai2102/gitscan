import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from backend.database.database import engine
from backend.routes.analysis_routes import router as analysis_router
from backend.services import job_service


DEFAULT_ALLOWED_ORIGINS = (
    "http://localhost:5173,"
    "http://127.0.0.1:5173,"
    "http://localhost:8080"
)


def _split_origins(value: str) -> list[str]:
    return [origin.strip() for origin in value.split(",") if origin.strip()]


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {"1", "true", "yes", "on"}


ALLOWED_ORIGINS = _split_origins(
    os.getenv("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS)
)

# Vercel preview deployments use generated subdomains.
ALLOW_VERCEL_PREVIEWS = _env_flag("ALLOW_VERCEL_PREVIEWS", False)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Jobs whose worker died with the pod can never finish.
    try:
        job_service.recover_stale_jobs()
    except Exception:
        # /ready reports database state; do not block startup here.
        print("Warning: could not recover stale analysis jobs.", flush=True)

    yield


app = FastAPI(
    title="GitScan API",
    description="GitHub Repository Analysis Platform",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_origin_regex=(
        r"^https://[a-z0-9-]+\.vercel\.app$"
        if ALLOW_VERCEL_PREVIEWS
        else None
    ),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(analysis_router)


@app.get("/")
def root():
    return {
        "message": "GitScan Backend is running"
    }


@app.get("/health")
def health():
    """Liveness probe. Does not touch the database."""

    return {"status": "ok"}


@app.get("/ready")
def ready():
    """Readiness probe. Verifies the database connection."""

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database is not reachable."
        )

    return {"status": "ready", "database": "ok"}
