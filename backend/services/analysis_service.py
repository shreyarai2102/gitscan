
from backend.analysis.testing import analyze_testing
from backend.analysis.activity import analyze_activity
from backend.analysis.issues import analyze_issues
from backend.analysis.pull_requests import analyze_pull_requests
from backend.analysis.contributors import analyze_contributors
from backend.analysis.documentation import analyze_documentation
from backend.analysis.scoring import calculate_overall_score
from backend.analysis.recommendations import get_all_recommendations

from backend.services.security_analysis_service import (
    analyze_repository_security
)


def analyze_repository_data(
    repository_data: dict,
    commits=None,
    issues=None,
    pull_requests=None,
    contributors=None,
    files=None,
    on_progress=None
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

    # Run the four security scanners.
    security_result = analyze_repository_security(
        repository_data,
        on_progress=on_progress
    )

    testing_result = analyze_testing(files or [])

    # Calculate the existing overall repository score.
    overall_score = calculate_overall_score(
        activity_score=activity_result.get("activity_score", 0),
        maintenance_score=issues_result.get("maintenance_score", 0),
        community_score=contributors_result.get("community_score", 0),
        collaboration_score=pull_requests_result.get("collaboration_score", 0),
        documentation_score=documentation_result["documentation_score"],
        security_score=(
           security_result["security_score"]
           if security_result.get("score_status") == "available"
           else None
        ),
        testing_score=testing_result["testing_score"]
    )

    analysis_data = {
        "activity": activity_result,
        "issues": issues_result,
        "pull_requests": pull_requests_result,
        "contributors": contributors_result,
        "documentation": documentation_result,
        "testing": testing_result,
        "security": security_result,
        "score": overall_score
    }

    recommendations = get_all_recommendations(
        analysis_data
    )

    return {
        "repository": repository_data,
        "analysis": {
            **analysis_data,
            "recommendations": recommendations
        }
    }
