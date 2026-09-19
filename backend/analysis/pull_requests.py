def analyze_pull_requests(pull_requests):

    if not pull_requests:
        return {
            "total_pull_requests": 0,
            "open_pull_requests": 0,
            "closed_pull_requests": 0,
            "collaboration_score": 0
        }

    open_pull_requests = 0
    closed_pull_requests = 0

    for pr in pull_requests:

        if pr.get("state") == "open":
            open_pull_requests += 1

        elif pr.get("state") == "closed":
            closed_pull_requests += 1

    total_pull_requests = open_pull_requests + closed_pull_requests

    if total_pull_requests >= 10:
        collaboration_score = 10
    elif total_pull_requests >= 5:
        collaboration_score = 7
    elif total_pull_requests >= 1:
        collaboration_score = 4
    else:
        collaboration_score = 0

    return {
        "total_pull_requests": total_pull_requests,
        "open_pull_requests": open_pull_requests,
        "closed_pull_requests": closed_pull_requests,
        "collaboration_score": collaboration_score
    }