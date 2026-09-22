from sqlalchemy.orm import Session

from backend.database.models import Repository, AnalysisResult


def create_repository(
    db: Session,
    name: str,
    owner: str,
    description: str = None,
    stars: int = 0,
    forks: int = 0,
    open_issues: int = 0,
    language: str = None,
    license: str = None,
    created_at=None,
    updated_at=None,
    default_branch: str = None
):
    repository = Repository(
        name=name,
        owner=owner,
        description=description,
        stars=stars,
        forks=forks,
        open_issues=open_issues,
        language=language,
        license=license,
        created_at=created_at,
        updated_at=updated_at,
        default_branch=default_branch
    )

    db.add(repository)
    db.commit()
    db.refresh(repository)

    return repository


def get_repository(db: Session, repository_id: int):
    return (
        db.query(Repository)
        .filter(Repository.id == repository_id)
        .first()
    )


def create_analysis_result(
    db: Session,
    repository_id: int,
    activity_score: int = 0,
    maintenance_score: int = 0,
    documentation_score: int = 0,
    community_score: int = 0,
    collaboration_score: int = 0,
    testing_score: int = 0,
    security_score: int = 0,
    overall_score: int = 0,
    recommendations: str = None
):
    analysis_result = AnalysisResult(
        repository_id=repository_id,
        activity_score=activity_score,
        maintenance_score=maintenance_score,
        documentation_score=documentation_score,
        community_score=community_score,
        collaboration_score=collaboration_score,
        testing_score=testing_score,
        security_score=security_score,
        overall_score=overall_score,
        recommendations=recommendations
    )

    db.add(analysis_result)
    db.commit()
    db.refresh(analysis_result)

    return analysis_result


def get_analysis_result(db: Session, analysis_id: int):
    return (
        db.query(AnalysisResult)
        .filter(AnalysisResult.id == analysis_id)
        .first()
    )