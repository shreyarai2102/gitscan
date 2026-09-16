from analysis.activity import analyze_activity
from analysis.issues import analyze_issues
from analysis.pull_requests import analyze_pull_requests
from analysis.contributors import analyze_contributors
from analysis.documentation import analyze_documentation
from analysis.security import analyze_security
def analyze_repository_data(
    repository_data: dict,
    commits=None,
    issues=None,
    pull_requests=None,
    contributors=None,
    files=None
):

    activity_result = analyze_activity(commits or [])
    issues_result = analyze_issues(issues or [])
    pull_requests_result = analyze_pull_requests(
        pull_requests or []
    )
    contributors_result = analyze_contributors(
        contributors or []
    )
    documentation_result = analyze_documentation(
        files or []
    )
    security_result = analyze_security(
    repository_data
    )
    return {
        "repository": repository_data,
        "analysis": {
            "activity": activity_result,
            "issues": issues_result,
            "pull_requests": pull_requests_result,
            "contributors": contributors_result,
            "documentation": documentation_result,
            "testing": None,
            "security": security_result,
        }
    }