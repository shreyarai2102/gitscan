from services.github_service import get_repository_metadata


def test_get_repository_metadata():
    data = get_repository_metadata(
        "shreyarai2102",
        "-IITGuwahati_DArepo"
    )

    assert data["name"] == "-IITGuwahati_DArepo"
    assert data["owner"] == "shreyarai2102"
    assert "stars" in data
    assert "forks" in data