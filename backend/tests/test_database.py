from backend.database.database import SessionLocal
from backend.database.crud import (
    create_repository,
    get_repository,
    create_analysis_result,
    get_analysis_result
)


def test_database_repository_crud():
    db = SessionLocal()

    try:
        repository = create_repository(
            db=db,
            name="pytest-repository",
            owner="pytest-user",
            description="Repository created for testing",
            stars=1,
            forks=0,
            open_issues=0,
            language="Python",
            license="MIT",
            default_branch="main"
        )

        assert repository.id is not None
        assert repository.name == "pytest-repository"

        fetched = get_repository(db, repository.id)

        assert fetched is not None
        assert fetched.name == "pytest-repository"

    finally:
        db.rollback()
        db.close()


def test_database_analysis_crud():
    db = SessionLocal()

    try:
        repository = create_repository(
            db=db,
            name="pytest-analysis-repository",
            owner="pytest-user",
            language="Python",
            default_branch="main"
        )

        analysis = create_analysis_result(
            db=db,
            repository_id=repository.id,
            activity_score=20,
            maintenance_score=20,
            documentation_score=15,
            community_score=15,
            collaboration_score=10,
            testing_score=10,
            security_score=5,
            overall_score=95,
            recommendations="Test recommendation"
        )

        assert analysis.id is not None
        assert analysis.repository_id == repository.id
        assert analysis.overall_score == 95

        fetched = get_analysis_result(db, analysis.id)

        assert fetched is not None
        assert fetched.overall_score == 95

    finally:
        db.rollback()
        db.close()