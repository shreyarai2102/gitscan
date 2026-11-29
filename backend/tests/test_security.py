from backend.analysis.security import analyze_security


def test_security_with_license():
    repository_data = {
        "license": "MIT",
        "open_issues": 5
    }

    result = analyze_security(repository_data)

    assert result["license_present"] is True
    assert result["security_score"] == 5


def test_security_without_license():
    repository_data = {
        "license": None,
        "open_issues": 0
    }

    result = analyze_security(repository_data)

    assert result["license_present"] is False
    assert result["security_score"] == 0