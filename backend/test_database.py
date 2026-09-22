from backend.database.database import SessionLocal
from backend.database.crud import (
    create_repository,
    get_repository,
    create_analysis_result,
    get_analysis_result
)


def main():
    db = SessionLocal()

    try:
        print("\n--- Testing Repository Insert ---")

        repository = create_repository(
            db=db,
            name="test-repository",
            owner="test-user",
            description="Test repository for GitScan database",
            stars=10,
            forks=2,
            open_issues=1,
            language="Python",
            license="MIT",
            default_branch="main"
        )

        print("Repository inserted successfully!")
        print("Repository ID:", repository.id)
        print("Repository Name:", repository.name)

        print("\n--- Testing Repository Retrieval ---")

        retrieved_repository = get_repository(
            db,
            repository.id
        )

        if retrieved_repository:
            print("Repository retrieved successfully!")
            print("Name:", retrieved_repository.name)
            print("Owner:", retrieved_repository.owner)
        else:
            print("Repository was not found.")

        print("\n--- Testing Analysis Result Insert ---")

        analysis = create_analysis_result(
            db=db,
            repository_id=repository.id,
            activity_score=80,
            maintenance_score=75,
            documentation_score=90,
            community_score=70,
            collaboration_score=85,
            testing_score=60,
            security_score=80,
            overall_score=77,
            recommendations="Improve test coverage."
        )

        print("Analysis result inserted successfully!")
        print("Analysis ID:", analysis.id)
        print("Overall Score:", analysis.overall_score)

        print("\n--- Testing Analysis Result Retrieval ---")

        retrieved_analysis = get_analysis_result(
            db,
            analysis.id
        )

        if retrieved_analysis:
            print("Analysis result retrieved successfully!")
            print("Overall Score:", retrieved_analysis.overall_score)
            print(
                "Recommendations:",
                retrieved_analysis.recommendations
            )
        else:
            print("Analysis result was not found.")

        print("\nAll database tests completed successfully!")

    except Exception as e:
        db.rollback()
        print("\nDatabase test failed!")
        print("Error:", e)

    finally:
        db.close()


if __name__ == "__main__":
    main()