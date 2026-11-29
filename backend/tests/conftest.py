"""Test configuration.

Use an in-memory SQLite database so the suite never touches production data.
Environment variables must be set before backend.database is imported.
"""

import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import pytest  # noqa: E402

from backend.database.database import Base, engine  # noqa: E402
from backend.database.models import (  # noqa: E402,F401
    AnalysisJob,
    AnalysisResult,
    Repository,
)


@pytest.fixture(scope="session", autouse=True)
def test_tables():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
