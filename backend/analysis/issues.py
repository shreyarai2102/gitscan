def analyze_issues(issues):
    if not issues:
        return {
            "total_issues": 0,
            "open_issues": 0,
            "closed_issues": 0
        }

    open_issues = 0
    closed_issues = 0

    for issue in issues:

        # Pull requests also appear in GitHub's issues API.
        # Ignore them for issue analysis.
        if "pull_request" in issue:
            continue

        if issue.get("state") == "open":
            open_issues += 1

        elif issue.get("state") == "closed":
            closed_issues += 1

    return {
        "total_issues": open_issues + closed_issues,
        "open_issues": open_issues,
        "closed_issues": closed_issues
    }