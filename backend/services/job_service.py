"""Background job management for repository analysis.

The API returns immediately and scans run in a single worker thread. This
keeps every HTTP request short enough for the RunPod HTTP proxy, which has
a 100-second timeout.
"""

import json
import os
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from backend.database.crud import create_analysis_result, create_repository
from backend.database.database import SessionLocal
from backend.database.models import AnalysisJob
from backend.services.analysis_service import analyze_repository_data
from backend.services.github_service import (
    get_repository_commits,
    get_repository_contributors,
    get_repository_issues,
    get_repository_metadata,
    get_repository_pull_requests,
    get_repository_tree,
)
from backend.utils.github_validator import extract_repo_details


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


# One scan at a time; the semaphore bounds queued work so the pod cannot be
# flooded with expensive requests.
MAX_QUEUED_JOBS = _env_int("JOB_QUEUE_SIZE", 4)
_queue_slots = threading.BoundedSemaphore(MAX_QUEUED_JOBS)
_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="gitscan-job")


SAFE_ERRORS = {
    "Repository not found": "Repository not found.",
    "GitHub API rate limit exceeded": (
        "GitHub rate limit exceeded. Please try again later."
    ),
    "Could not connect to GitHub": "GitHub is temporarily unavailable.",
    "GitHub API request timed out": "GitHub request timed out. Try again.",
    "download size limit": "Repository is too large to analyze.",
    "exceeds the size limit": "Repository is too large to analyze.",
    "too many files": "Repository contains too many files to analyze.",
    "Unsafe path detected": "Repository archive could not be processed.",
}


def _safe_error(error: Exception) -> str:
    """Map internal exceptions to messages safe to return to a browser."""

    message = str(error)

    for needle, safe_message in SAFE_ERRORS.items():
        if needle in message:
            return safe_message

    return "Analysis failed. Please try again later."


def _now() -> datetime:
    return datetime.utcnow()


def _update_job(job_id: str, **changes) -> None:
    with SessionLocal() as db:
        job = (
            db.query(AnalysisJob)
            .filter(AnalysisJob.job_id == job_id)
            .first()
        )

        if job is None:
            return

        for key, value in changes.items():
            setattr(job, key, value)

        status = changes.get("status")

        if status == "running" and job.started_at is None:
            job.started_at = _now()

        if status in ("completed", "failed"):
            job.completed_at = _now()

        db.commit()


def _report_progress(job_id: str, stage: str, percent: int) -> None:
    _update_job(job_id, stage=stage, progress=percent)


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


def submit_job(repo_url: str) -> str | None:
    """Queue an analysis. Returns None when the queue is full."""

    if not _queue_slots.acquire(blocking=False):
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
            )
            db.add(job)
            db.commit()

        _executor.submit(_run_job, job_id, repo_url)

    except Exception:
        _queue_slots.release()
        raise

    return job_id


def _persist_result(repository_data: dict, result: dict) -> None:
    """Save repository metadata and scores, as the old sync route did."""

    db = SessionLocal()

    try:
        repository = create_repository(
            db=db,
            name=repository_data["name"],
            owner=repository_data["owner"],
            description=repository_data["description"],
            stars=repository_data["stars"],
            forks=repository_data["forks"],
            open_issues=repository_data["open_issues"],
            language=repository_data["language"],
            license=repository_data["license"],
            default_branch=repository_data["default_branch"],
        )

        score = result["analysis"]["score"]

        create_analysis_result(
            db=db,
            repository_id=repository.id,
            activity_score=score["activity_score"],
            maintenance_score=score["maintenance_score"],
            documentation_score=score["documentation_score"],
            community_score=score["community_score"],
            collaboration_score=score["collaboration_score"],
            testing_score=score["testing_score"],
            security_score=score["security_score"],
            overall_score=score["overall_score"],
            recommendations=json.dumps(
                result["analysis"]["recommendations"]
            ),
        )

    finally:
        db.close()


def _run_job(job_id: str, repo_url: str) -> None:
    try:
        _update_job(
            job_id,
            status="running",
            stage="starting",
            progress=5,
        )

        owner, repository = extract_repo_details(repo_url)

        _report_progress(job_id, "metadata", 10)

        repository_data = get_repository_metadata(owner, repository)
        commits = get_repository_commits(owner, repository)
        issues = get_repository_issues(owner, repository)
        pull_requests = get_repository_pull_requests(owner, repository)
        contributors = get_repository_contributors(owner, repository)
        files = get_repository_tree(
            owner,
            repository,
            repository_data["default_branch"],
        )

        _report_progress(job_id, "analysis", 25)

        result = analyze_repository_data(
            repository_data,
            commits,
            issues,
            pull_requests,
            contributors,
            files,
            on_progress=lambda stage, percent: _report_progress(
                job_id, stage, percent
            ),
        )

        _persist_result(repository_data, result)

        _update_job(
            job_id,
            status="completed",
            stage="complete",
            progress=100,
            result=json.dumps(result),
        )

    except Exception as error:
        _update_job(
            job_id,
            status="failed",
            stage="failed",
            error=_safe_error(error),
        )

    finally:
        _queue_slots.release()


def recover_stale_jobs() -> None:
    """Fail jobs left behind by a pod restart; their worker is gone."""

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
