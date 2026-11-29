from backend.analysis.testing import analyze_testing
from backend.analysis.scoring import calculate_overall_score
from backend.analysis.recommendations import get_all_recommendations 
from backend.analysis.security import analyze_security 


def test_testing_with_test_files():
    files = [
        {"path": "tests/test_main.py"},
        {"path": "src/app.py"}
    ]

    result = analyze_testing(files)

    assert result["testing_present"] is True
    assert "tests/test_main.py" in result["test_files"]
    assert result["testing_score"] == 10


def test_testing_without_test_files():
    files = [
        {"path": "src/app.py"},
        {"path": "README.md"}
    ]

    result = analyze_testing(files)

    assert result["testing_present"] is False
    assert result["test_files"] == []
    assert result["testing_score"] == 0


def test_testing_with_empty_files():
    result = analyze_testing([])

    assert result["testing_present"] is False
    assert result["test_files"] == []
    assert result["testing_score"] == 0


def test_scoring_low():
    result = calculate_overall_score(
        activity_score=10,
        maintenance_score=5,
        documentation_score=5,
        community_score=5,
        collaboration_score=5,
        testing_score=0,
        security_score=0
    )

    assert result["overall_score"] == 30
    assert result["max_score"] == 100
    assert result["grade"] == "Poor"


def test_scoring_medium():
    result = calculate_overall_score(
        activity_score=15,
        maintenance_score=15,
        documentation_score=10,
        community_score=10,
        collaboration_score=5,
        testing_score=5,
        security_score=5
    )

    assert result["overall_score"] == 65
    assert result["grade"] == "Good"


def test_scoring_maximum():
    result = calculate_overall_score(
        activity_score=20,
        maintenance_score=20,
        documentation_score=15,
        community_score=15,
        collaboration_score=10,
        testing_score=10,
        security_score=10
    )

    assert result["overall_score"] == 100
    assert result["max_score"] == 100
    assert result["grade"] == "Excellent"
def test_recommendations_with_missing_features():
    analysis = {
        "documentation": {
            "readme_present": False,
            "documentation_score": 5
        },
        "security": {
            "license_present": False
        },
        "testing": {
            "testing_present": False
        },
        "activity": {
            "total_commits": 0
        },
        "contributors": {
            "total_contributors": 1
        }
    }

    result = get_all_recommendations(analysis)

    assert len(result["weak_areas"]) > 0
    assert len(result["recommendations"]) > 0
    assert len(result["documentation"]) > 0
    assert len(result["maintenance"]) > 0
    assert len(result["collaboration"]) > 0
    assert len(result["security"]) > 0


def test_recommendations_with_good_repository():
    analysis = {
        "documentation": {
            "readme_present": True,
            "documentation_score": 15
        },
        "security": {
            "license_present": True
        },
        "testing": {
            "testing_present": True
        },
        "activity": {
            "total_commits": 10
        },
        "contributors": {
            "total_contributors": 5
        }
    }

    result = get_all_recommendations(analysis)

    assert len(result["strengths"]) > 0
    assert result["weak_areas"] == []
    assert result["recommendations"] == []


def test_recommendations_with_empty_analysis():
    result = get_all_recommendations({})

    assert isinstance(result["strengths"], list)
    assert isinstance(result["weak_areas"], list)
    assert isinstance(result["recommendations"], list)
def test_security_with_license():
    repository_data = {
        "license": {
            "name": "MIT License"
        }
    }

    result = analyze_security(repository_data)

    assert result["license_present"] is True
    assert result["security_score"] == 5
def test_security_without_license():
    repository_data = {}

    result = analyze_security(repository_data)

    assert result["license_present"] is False
    assert result["security_score"] == 0