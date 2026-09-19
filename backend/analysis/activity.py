def analyze_activity(commits):

    if not commits:
        return {
            "total_commits": 0,
            "latest_commit": None,
            "latest_commit_date": None,
            "activity_score": 0
        }

    total_commits = len(commits)

    if total_commits >= 50:
        activity_score = 10
    elif total_commits >= 20:
        activity_score = 7
    elif total_commits >= 5:
        activity_score = 4
    else:
        activity_score = 2

    return {
        "total_commits": total_commits,
        "latest_commit": commits[0].get("commit", {}).get("message"),
        "latest_commit_date": (
            commits[0]
            .get("commit", {})
            .get("author", {})
            .get("date")
        ),
        "activity_score": activity_score
    }