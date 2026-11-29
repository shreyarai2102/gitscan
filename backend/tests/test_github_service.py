import os

import pytest

from backend.services.github_service import get_repository_metadata

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_LIVE_TESTS") != "true",
    reason="Requires live GitHub API access",
)


def test_get_repository_metadata():
    data = get_repository_metadata(
        "shreyarai2102",
        "Dynamic-Pricing-Urban-Parking"
    )

    assert data["name"] == "Dynamic-Pricing-Urban-Parking"
    assert data["owner"] == "shreyarai2102"
    assert "stars" in data
    assert "forks" in data