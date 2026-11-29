from backend.analysis.recommendations import (
    identify_strengths,
    identify_weak_areas,
    generate_recommendations,
    generate_testing_recommendations,
    generate_maintenance_recommendations,
    generate_collaboration_recommendations,
    generate_security_recommendations,
    get_all_recommendations
)


def test_identify_strengths():
    analysis = {
        "documentation": {
            "readme_present": True,
            "documentation_score": 15
        },
        "security": {
            "license_present": True
        }
    }

    result = identify_strengths(analysis)

    assert len(result) == 3


def test_identify_weak_areas():
    analysis = {
        "documentation": {
            "readme_present": False,
            "documentation_score": 0
        },
        "security": {
            "license_present": False
        }
    }

    result = identify_weak_areas(analysis)

    assert len(result) == 6


def test_generate_recommendations():
    analysis = {
        "documentation": {
            "readme_present": False,
            "documentation_score": 0
        },
        "security": {
            "license_present": False
        }
    }

    result = generate_recommendations(analysis)

    assert len(result) == 3


def test_testing_recommendations():
    analysis = {
        "testing": {
            "testing_present": False
        }
    }

    result = generate_testing_recommendations(analysis)

    assert len(result) == 1


def test_maintenance_recommendations():
    analysis = {
        "activity": {
            "total_commits": 0
        }
    }

    result = generate_maintenance_recommendations(analysis)

    assert len(result) == 1


def test_collaboration_recommendations():
    analysis = {
        "contributors": {
            "total_contributors": 1
        }
    }

    result = generate_collaboration_recommendations(analysis)

    assert len(result) == 1


def test_security_recommendations():
    analysis = {
        "security": {
            "license_present": False
        }
    }

    result = generate_security_recommendations(analysis)

    assert len(result) == 1


def test_all_recommendations():
    analysis = {
        "documentation": {
            "readme_present": False,
            "documentation_score": 0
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

    assert "strengths" in result
    assert "weak_areas" in result
    assert "recommendations" in result
    assert "documentation" in result
    assert "testing" in result
    assert "maintenance" in result
    assert "collaboration" in result
    assert "security" in result