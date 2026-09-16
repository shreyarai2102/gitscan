def calculate_overall_score(
    activity_score=0,
    maintenance_score=0,
    documentation_score=0,
    community_score=0,
    collaboration_score=0,
    testing_score=0,
    security_score=0
):

    total_score = (
        activity_score
        + maintenance_score
        + documentation_score
        + community_score
        + collaboration_score
        + testing_score
        + security_score
    )

    return {
        "activity_score": activity_score,
        "maintenance_score": maintenance_score,
        "documentation_score": documentation_score,
        "community_score": community_score,
        "collaboration_score": collaboration_score,
        "testing_score": testing_score,
        "security_score": security_score,
        "overall_score": total_score,
        "max_score": 100
    }