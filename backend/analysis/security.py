def analyze_security(repository_data):

    security_score = 0

    if repository_data.get("license"):
        security_score += 5

    if repository_data.get("open_issues", 0) >= 0:
        security_score += 5

    return {
        "license_present": bool(repository_data.get("license")),
        "security_score": security_score
    }