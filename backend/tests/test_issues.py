from backend.analysis.issues import analyze_issues


def test_issue_analysis():
    issues = [
        {"state": "closed"},
        {"state": "closed"},
        {"state": "open"}
    ]

    result = analyze_issues(issues)

    assert result["total_issues"] == 3
    assert result["open_issues"] == 1
    assert result["closed_issues"] == 2
    assert result["maintenance_score"] == 16


def test_empty_issues():
    result = analyze_issues([])

    assert result["total_issues"] == 0
    assert result["open_issues"] == 0
    assert result["closed_issues"] == 0
    assert result["maintenance_score"] == 10