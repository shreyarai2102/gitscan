from backend.analysis.pull_requests import analyze_pull_requests


def test_pull_request_analysis():
    pull_requests = [
        {"state": "open"},
        {"state": "closed"},
        {"state": "open"}
    ]

    result = analyze_pull_requests(pull_requests)

    assert result["total_pull_requests"] == 3
    assert result["open_pull_requests"] == 2
    assert result["closed_pull_requests"] == 1


def test_empty_pull_requests():
    result = analyze_pull_requests([])

    assert result["total_pull_requests"] == 0