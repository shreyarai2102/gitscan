def analyze_pull_requests(pull_requests):

    if not pull_requests:
        return {
            "total_pull_requests": 0,
            "open_pull_requests": 0,
            "closed_pull_requests": 0
        }

    open_pull_requests = 0
    closed_pull_requests = 0

    for pr in pull_requests:

        if pr.get("state") == "open":
            open_pull_requests += 1

        elif pr.get("state") == "closed":
            closed_pull_requests += 1

    return {
        "total_pull_requests": open_pull_requests + closed_pull_requests,
        "open_pull_requests": open_pull_requests,
        "closed_pull_requests": closed_pull_requests
    }