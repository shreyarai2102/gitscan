from backend.analysis.activity import analyze_activity


def test_activity_analysis():
    commits = [
        {
            "commit": {
                "message": "Initial commit",
                "author": {
                    "date": "2026-01-01T00:00:00Z"
                }
            }
        }
    ]

    result = analyze_activity(commits)

    assert result["total_commits"] == 1
    assert result["latest_commit"] == "Initial commit"


def test_empty_activity():
    result = analyze_activity([])

    assert result["total_commits"] == 0