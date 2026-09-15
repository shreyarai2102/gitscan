from fastapi import APIRouter, HTTPException
from utils.github_validator import extract_repo_details
from services.github_service import get_repository_metadata
from services.analysis_service import analyze_repository_data
#created api router wowwwww
router = APIRouter(
    prefix="/api",
    tags=["Analysis"]
)
@router.get("/analyze")
def analyze_repository(repo_url: str):

    try:
        owner, repository = extract_repo_details(repo_url)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    try:
        repository_data = get_repository_metadata(
            owner,
            repository  
        )
        result = analyze_repository_data(repository_data)

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    return result