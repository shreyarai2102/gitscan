def analyze_activity(commits):
    if not commits:
        return {
            "total_commits": 0,
            "message": "No commit data available"
        }

    return {
        "total_commits": len(commits),
        "latest_commit": commits[0].get("commit", {}).get("message"),
        "latest_commit_date": (
            commits[0]
            .get("commit", {})
            .get("author", {})
            .get("date")
        )
    }