"""Tests for the database-backed local worker and job submission modes."""

from datetime import datetime, timedelta

from backend.database.database import SessionLocal
from backend.database.models import AnalysisJob


def _add_job(job_id, status="queued", started_at=None, created_at=None):
    with SessionLocal() as db:
        job = AnalysisJob(
            job_id=job_id,
            repo_url="https://github.com/octocat/Hello-World",
            status=status,
            stage=status,
            progress=0,
            started_at=started_at,
            created_at=created_at or datetime.utcnow(),
        )
        db.add(job)
        db.commit()


def _delete_job(job_id):
    with SessionLocal() as db:
        db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).delete()
        db.commit()


def test_worker_mode_queues_without_inline_executor(monkeypatch):
    from backend.services import job_service

    monkeypatch.setattr(job_service, "WORKER_MODE", True)
    monkeypatch.setattr(job_service, "MAX_QUEUED_JOBS", 10)

    def forbidden(*args, **kwargs):
        raise AssertionError("inline executor must not be used in worker mode")

    monkeypatch.setattr(job_service._executor, "submit", forbidden)

    job_id = job_service.submit_job(
        "https://github.com/octocat/Hello-World"
    )

    try:
        assert job_id
        with SessionLocal() as db:
            job = (
                db.query(AnalysisJob)
                .filter(AnalysisJob.job_id == job_id)
                .first()
            )
            assert job is not None
            assert job.status == "queued"
            assert job.stage == "queued"
    finally:
        _delete_job(job_id)


def test_worker_mode_rejects_queue_full(monkeypatch):
    from backend.services import job_service

    monkeypatch.setattr(job_service, "WORKER_MODE", True)
    monkeypatch.setattr(job_service, "MAX_QUEUED_JOBS", 1)

    _add_job("worker-queue-full")

    try:
        assert (
            job_service.submit_job(
                "https://github.com/octocat/Hello-World"
            )
            is None
        )
    finally:
        _delete_job("worker-queue-full")


def test_claim_next_job_takes_only_queued_work():
    from backend import worker

    _add_job("claim-queued", "queued")
    _add_job("claim-running", "running")

    try:
        assert worker.claim_next_job() == (
            "claim-queued",
            "https://github.com/octocat/Hello-World",
        )
        assert worker.claim_next_job() is None

        with SessionLocal() as db:
            queued = (
                db.query(AnalysisJob)
                .filter(AnalysisJob.job_id == "claim-queued")
                .first()
            )
            running = (
                db.query(AnalysisJob)
                .filter(AnalysisJob.job_id == "claim-running")
                .first()
            )
            assert queued.status == "running"
            assert queued.stage == "claimed"
            assert running.status == "running"
    finally:
        _delete_job("claim-queued")
        _delete_job("claim-running")


def test_worker_recovers_only_stale_running_jobs(monkeypatch):
    from backend import worker

    monkeypatch.setattr(worker, "STALE_MINUTES", 30)
    old = datetime.utcnow() - timedelta(minutes=60)

    _add_job("stale-running", "running", started_at=old)
    _add_job("fresh-running", "running", started_at=datetime.utcnow())
    _add_job("stale-queued", "queued")

    try:
        assert worker.recover_stale_jobs() == 1

        with SessionLocal() as db:
            stale = (
                db.query(AnalysisJob)
                .filter(AnalysisJob.job_id == "stale-running")
                .first()
            )
            fresh = (
                db.query(AnalysisJob)
                .filter(AnalysisJob.job_id == "fresh-running")
                .first()
            )
            queued = (
                db.query(AnalysisJob)
                .filter(AnalysisJob.job_id == "stale-queued")
                .first()
            )
            assert stale.status == "failed"
            assert "worker restart" in stale.error
            assert fresh.status == "running"
            assert queued.status == "queued"
    finally:
        _delete_job("stale-running")
        _delete_job("fresh-running")
        _delete_job("stale-queued")


def test_shared_runner_completes_job(monkeypatch):
    from backend.services import analysis_runner
    from backend.services.job_service import get_job

    monkeypatch.setattr(
        analysis_runner,
        "extract_repo_details",
        lambda url: ("octocat", "Hello-World"),
    )
    monkeypatch.setattr(
        analysis_runner,
        "get_repository_metadata",
        lambda *args, **kwargs: {
            "name": "Hello-World",
            "owner": "octocat",
            "default_branch": "main",
        },
    )
    monkeypatch.setattr(
        analysis_runner, "get_repository_commits", lambda *a, **k: []
    )
    monkeypatch.setattr(
        analysis_runner, "get_repository_issues", lambda *a, **k: []
    )
    monkeypatch.setattr(
        analysis_runner, "get_repository_pull_requests", lambda *a, **k: []
    )
    monkeypatch.setattr(
        analysis_runner, "get_repository_contributors", lambda *a, **k: []
    )
    monkeypatch.setattr(
        analysis_runner, "get_repository_tree", lambda *a, **k: []
    )
    monkeypatch.setattr(analysis_runner, "_persist_result", lambda *a, **k: None)
    monkeypatch.setattr(
        analysis_runner,
        "analyze_repository_data",
        lambda *a, **k: {
            "analysis": {"score": {}, "recommendations": []}
        },
    )

    _add_job("runner-complete")

    try:
        analysis_runner.run_analysis_job(
            "runner-complete",
            "https://github.com/octocat/Hello-World",
        )
        job = get_job("runner-complete")
        assert job["status"] == "completed"
        assert job["progress"] == 100
        assert job["result"]["analysis"]["recommendations"] == []
    finally:
        _delete_job("runner-complete")
