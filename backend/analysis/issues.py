def analyze_issues(issues):
    if not issues:
        return {
            "total_issues": 0,
            "open_issues": 0,
            "closed_issues": 0,
            "maintenance_score": 10
        }

    open_issues = 0
    closed_issues = 0

    for issue in issues:
        if "pull_request" in issue:
            continue

        if issue.get("state") == "open":
            open_issues += 1

        elif issue.get("state") == "closed":
            closed_issues += 1

    total_issues = open_issues + closed_issues

    if total_issues == 0:
        maintenance_score = 10
    else:
        closure_ratio = closed_issues / total_issues

        if closure_ratio >= 0.8:
            maintenance_score = 20
        elif closure_ratio >= 0.6:
            maintenance_score = 16
        elif closure_ratio >= 0.4:
            maintenance_score = 12
        elif closure_ratio >= 0.2:
            maintenance_score = 8
        else:
            maintenance_score = 4

    return {
        "total_issues": total_issues,
        "open_issues": open_issues,
        "closed_issues": closed_issues,
        "maintenance_score": maintenance_score
    }