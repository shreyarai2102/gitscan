from backend.database.database import Base, engine
from backend.database.models import AnalysisResult, Repository  # noqa: F401


def create_tables() -> None:
    """Create tables that do not exist yet."""

    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    print("Creating database tables...")
    create_tables()
    print("Database tables created successfully!")
