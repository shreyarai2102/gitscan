from backend.database.database import SessionLocal
from backend.database.crud import create_repository, create_analysis_result

import json

from fastapi import APIRouter, HTTPException

from backend.utils.github_validator import extract_repo_details

from backend.services.github_service import (
    get_repository_metadata,
    get_repository_commits,
    get_repository_issues,
    get_repository_pull_requests,
    get_repository_contributors,
    get_repository_tree
)

from backend.services.analysis_service import analyze_repository_data


# Created an API router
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

        commits = get_repository_commits(
            owner,
            repository
        )

        issues = get_repository_issues(
            owner,
            repository
        )

        pull_requests = get_repository_pull_requests(
            owner,
            repository
        )

        contributors = get_repository_contributors(
            owner,
            repository
        )

        files = get_repository_tree(
            owner,
            repository,
            repository_data["default_branch"]
        )

        result = analyze_repository_data(
            repository_data,
            commits,
            issues,
            pull_requests,
            contributors,
            files
        )

    except Exception as error:
        error_message = str(error)

        if error_message == "Repository not found":
            raise HTTPException(
                status_code=404,
                detail=error_message
            )

        if error_message == "GitHub API rate limit exceeded":
            raise HTTPException(
                status_code=429,
                detail=error_message
            )

        raise HTTPException(
            status_code=502,
            detail=f"GitHub/Analysis error: {error_message}"
        )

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
            default_branch=repository_data["default_branch"]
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
            )
        )

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(error)}"
        )

    finally:
        db.close()

    return result