from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field

from backend.services import job_service
from backend.utils.github_validator import extract_repo_details
from backend.utils.rate_limit import enforce_rate_limit


router = APIRouter(
    prefix="/api",
    tags=["Analysis"]
)


class AnalyzeRequest(BaseModel):
    repo_url: str = Field(..., min_length=1, max_length=2048)


@router.post("/analyze", status_code=status.HTTP_202_ACCEPTED)
def enqueue_analysis(payload: AnalyzeRequest, request: Request):
    """Validate the URL and hand the scan to a background worker."""

    enforce_rate_limit(request)

    repo_url = payload.repo_url.strip()

    try:
        extract_repo_details(repo_url)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    job_id = job_service.submit_job(repo_url)

    if job_id is None:
        raise HTTPException(
            status_code=429,
            detail="Too many analyses are queued. Try again shortly."
        )

    return {"job_id": job_id, "status": "queued"}


@router.get("/analyze/{job_id}")
def get_analysis_job(job_id: str):
    """Poll job state, progress and the final result."""

    job = job_service.get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis job not found."
        )

    return job
