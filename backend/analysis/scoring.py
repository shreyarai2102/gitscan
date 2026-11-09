
def calculate_overall_score(
    activity_score=0,
    maintenance_score=0,
    documentation_score=0,
    community_score=0,
    collaboration_score=0,
    testing_score=0,
    security_score=None
):
    scores = {
        "activity_score": activity_score,
        "maintenance_score": maintenance_score,
        "documentation_score": documentation_score,
        "community_score": community_score,
        "collaboration_score": collaboration_score,
        "testing_score": testing_score,
        "security_score": security_score
    }

    # Exclude unavailable categories from the calculation.
    available_scores = {
        key: value
        for key, value in scores.items()
        if value is not None
    }

    earned_score = sum(available_scores.values())
    available_max_score = 100 if security_score is not None else 90

    # Normalize to 100 for consistent repository comparisons.
    total_score = round(
        (earned_score / available_max_score) * 100, 2
    ) if available_max_score else 0

    if total_score >= 80:
        grade = "Excellent"
    elif total_score >= 60:
        grade = "Good"
    elif total_score >= 40:
        grade = "Needs Attention"
    else:
        grade = "Poor"

    return {
        **scores,
        "overall_score": total_score,
        "earned_score": earned_score,
        "available_max_score": available_max_score,
        "max_score": 100,
        "grade": grade,
        "security_score_status": (
            "available" if security_score is not None else "unavailable"
        )
    }
