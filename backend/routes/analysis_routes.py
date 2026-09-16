from fastapi import APIRouter, HTTPException
from utils.github_validator import extract_repo_details
from services.github_service import (
    get_repository_metadata,
    get_repository_commits,
    get_repository_issues,
    get_repository_pull_requests,
    get_repository_contributors,
    get_repository_tree
)
from services.analysis_service import analyze_repository_data
#created an API router wowwwww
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
        commits = get_repository_commits(owner, repository)
        issues = get_repository_issues(owner, repository)
        pull_requests = get_repository_pull_requests(owner, repository)
        contributors = get_repository_contributors(owner, repository)
        files = get_repository_tree(owner,repository, repository_data["default_branch"])
        result = analyze_repository_data(repository_data, commits, issues, pull_requests, contributors, files) #Pass files to analysis

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    return result