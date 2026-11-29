"""Database-backed GitScan worker.

Run this in a local Docker container with the full (CodeQL-enabled) image.
It claims queued jobs from the same Postgres database used by the RunPod API,
runs the scanners locally, and writes progress and results back to the job
row. No inbound port or public tunnel is required.
"""

import os
import signal
import sys
import time
from datetime import datetime, timedelta

from sqlalchemy import and_, or_

from backend.database.database import SessionLocal
from backend.database.models import AnalysisJob
from backend.services.analysis_runner import run_analysis_job


def _env_int(name: str, default: int, minimum: int = 1) -> int:
    try:
        return max(minimum, int(os.getenv(name, str(default))))
    except (TypeError, ValueError):
        return default


POLL_SECONDS = _env_int("WORKER_POLL_SECONDS", 2)
STALE_MINUTES = _env_int("WORKER_STALE_MINUTES", 30)

_running = True


def _now() -> datetime:
    return datetime.utcnow()


def _stop(signum, frame) -> None:
    global _running
    _running = False


def recover_stale_jobs() -> int:
    """Fail jobs whose worker disappeared before they finished."""

    cutoff = _now() - timedelta(minutes=STALE_MINUTES)

    with SessionLocal() as db:
        jobs = (
            db.query(AnalysisJob)
            .filter(AnalysisJob.status == "running")
            .filter(
                or_(
                    AnalysisJob.started_at < cutoff,
                    and_(
                        AnalysisJob.started_at.is_(None),
                        AnalysisJob.created_at < cutoff,
                    ),
                )
            )
            .all()
        )

        for job in jobs:
            job.status = "failed"
            job.stage = "failed"
            job.error = "Analysis was interrupted by a worker restart."
            job.completed_at = _now()

        db.commit()
        return len(jobs)


def claim_next_job() -> tuple[str, str] | None:
    """Atomically claim the oldest queued job for this worker."""

    with SessionLocal() as db:
        job = (
            db.query(AnalysisJob)
            .filter(AnalysisJob.status == "queued")
            .order_by(AnalysisJob.created_at.asc(), AnalysisJob.id.asc())
            .first()
        )

        if job is None:
            return None

        claimed = (
            db.query(AnalysisJob)
            .filter(
                AnalysisJob.job_id == job.job_id,
                AnalysisJob.status == "queued",
            )
            .update(
                {
                    "status": "running",
                    "stage": "claimed",
                    "progress": 1,
                    "started_at": _now(),
                },
                synchronize_session=False,
            )
        )
        db.commit()

        if not claimed:
            return None

        return job.job_id, job.repo_url


def main() -> int:
    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    recovered = recover_stale_jobs()
    print(
        f"GitScan worker started (poll={POLL_SECONDS}s, "
        f"stale_after={STALE_MINUTES}m, recovered={recovered})",
        flush=True,
    )

    while _running:
        claimed = claim_next_job()

        if claimed is None:
            time.sleep(POLL_SECONDS)
            continue

        job_id, repo_url = claimed
        print(f"Claimed job {job_id}: {repo_url}", flush=True)

        try:
            run_analysis_job(job_id, repo_url)
        except Exception as error:  # pragma: no cover - runner handles errors
            print(f"Unexpected worker error on {job_id}: {error}", flush=True)

        print(f"Finished job {job_id}", flush=True)

    print("GitScan worker stopped.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
