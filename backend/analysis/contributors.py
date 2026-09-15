def analyze_contributors(contributors):

    if not contributors:
        return {
            "total_contributors": 0,
            "top_contributors": []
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

    return {
        "total_contributors": len(contributor_data),
        "top_contributors": contributor_data[:5]
    }