from backend.analysis.contributors import analyze_contributors


def test_contributor_analysis():
    contributors = [
        {"login": "user1", "contributions": 10},
        {"login": "user2", "contributions": 5},
        {"login": "user3", "contributions": 20}
    ]

    result = analyze_contributors(contributors)

    assert result["total_contributors"] == 3
    assert result["top_contributors"][0]["username"] == "user3"
    assert result["top_contributors"][0]["contributions"] == 20


def test_empty_contributors():
    result = analyze_contributors([])

    assert result["total_contributors"] == 0
    assert result["top_contributors"] == []