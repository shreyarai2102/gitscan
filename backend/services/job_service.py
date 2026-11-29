"""Job submission API and optional inline worker.

By default the API executes scans in a single background thread. With
``JOB_EXECUTION_MODE=worker`` it only persists queued jobs; a separate local
Docker worker claims them from the same database. Both paths use
``analysis_runner.run_analysis_job`` so scanner behaviour stays identical.
"""

import json
import os
import threading
import uuid
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

from backend.database.database import SessionLocal
from backend.database.models import AnalysisJob


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


JOB_EXECUTION_MODE = (
    os.getenv("JOB_EXECUTION_MODE", "inline").strip().lower()
)
WORKER_MODE = JOB_EXECUTION_MODE == "worker"

# One scan at a time; the semaphore bounds queued work so the pod cannot be
# flooded with expensive requests when running inline.
MAX_QUEUED_JOBS = _env_int("JOB_QUEUE_SIZE", 4)
_queue_slots = threading.BoundedSemaphore(MAX_QUEUED_JOBS)
_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="gitscan-job")


def _now() -> datetime:
    return datetime.utcnow()


def get_job(job_id: str) -> dict | None:
    """Return a JSON-safe snapshot of a job."""

    with SessionLocal() as db:
        job = (
            db.query(AnalysisJob)
            .filter(AnalysisJob.job_id == job_id)
            .first()
        )

        if job is None:
            return None

        return {
            "job_id": job.job_id,
            "status": job.status,
            "stage": job.stage,
            "progress": job.progress,
            "result": json.loads(job.result) if job.result else None,
            "error": job.error,
            "created_at": (
                job.created_at.isoformat() if job.created_at else None
            ),
            "completed_at": (
                job.completed_at.isoformat() if job.completed_at else None
            ),
        }


def _queued_count() -> int:
    with SessionLocal() as db:
        return (
            db.query(AnalysisJob)
            .filter(AnalysisJob.status == "queued")
            .count()
        )


def submit_job(repo_url: str) -> str | None:
    """Queue an analysis. Returns None when the queue is full."""

    if WORKER_MODE:
        # The worker process is separate, so enforce the bound in the shared
        # database rather than with an in-process semaphore.
        if _queued_count() >= MAX_QUEUED_JOBS:
            return None
    elif not _queue_slots.acquire(blocking=False):
        return None

    job_id = str(uuid.uuid4())

    try:
        with SessionLocal() as db:
            job = AnalysisJob(
                job_id=job_id,
                repo_url=repo_url,
                status="queued",
                stage="queued",
                progress=0,
                created_at=_now(),
            )
            db.add(job)
            db.commit()

        if not WORKER_MODE:
            from backend.services.analysis_runner import run_analysis_job

            _executor.submit(run_analysis_job, job_id, repo_url)

    except Exception:
        if not WORKER_MODE:
            _queue_slots.release()
        raise

    return job_id


def recover_stale_jobs() -> None:
    """Fail jobs left behind by an inline pod restart.

    In worker mode the API restart does not affect the local worker, so queued
    and running jobs must be left alone. The worker performs its own stale-job
    recovery on startup.
    """

    if WORKER_MODE:
        return

    with SessionLocal() as db:
        (
            db.query(AnalysisJob)
            .filter(AnalysisJob.status.in_(("queued", "running")))
            .update(
                {
                    "status": "failed",
                    "stage": "failed",
                    "error": "Analysis was interrupted by a service restart.",
                    "completed_at": _now(),
                },
                synchronize_session=False,
            )
        )
        db.commit()
