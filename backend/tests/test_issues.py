from analysis.issues import analyze_issues


def test_issue_analysis():
    issues = [
        {"state": "open"},
        {"state": "closed"},
        {"state": "open"}
    ]

    result = analyze_issues(issues)

    assert result["total_issues"] == 3
    assert result["open_issues"] == 2
    assert result["closed_issues"] == 1


def test_empty_issues():
    result = analyze_issues([])

    assert result["total_issues"] == 0