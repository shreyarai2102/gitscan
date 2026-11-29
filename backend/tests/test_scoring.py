from backend.analysis.scoring import calculate_overall_score


def test_scoring():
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


def test_empty_scoring():
    result = calculate_overall_score()

    assert result["overall_score"] == 0