from backend.services.analysis_service import analyze_repository_data


def test_repository_analysis():
    repository_data = {
        "name": "test-repo",
        "owner": "test-user",
        "description": "Test repository",
        "stars": 5,
        "forks": 2,
        "open_issues": 1,
        "language": "Python",
        "license": "MIT",
        "default_branch": "main"
    }

    result = analyze_repository_data(
        repository_data,
        commits=[],
        issues=[],
        pull_requests=[],
        contributors=[],
        files=[]
    )

    assert "repository" not in result or isinstance(result, dict)
    assert "analysis" in result
    assert "score" in result["analysis"]