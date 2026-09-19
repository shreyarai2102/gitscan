def analyze_contributors(contributors):

    if not contributors:
        return {
            "total_contributors": 0,
            "top_contributors": [],
            "community_score": 0
        }

    contributor_data = []

    for contributor in contributors:
        contributor_data.append({
            "username": contributor.get("login"),
            "contributions": contributor.get("contributions", 0)
        })

    contributor_data.sort(
        key=lambda x: x["contributions"],
        reverse=True
    )

    total_contributors = len(contributor_data)

    if total_contributors >= 10:
        community_score = 10
    elif total_contributors >= 5:
        community_score = 7
    elif total_contributors >= 2:
        community_score = 4
    else:
        community_score = 2

    return {
        "total_contributors": total_contributors,
        "top_contributors": contributor_data[:5],
        "community_score": community_score
    }