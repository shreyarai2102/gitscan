"""Tests for bundled offline demo data."""

import pytest
import requests

from backend.services import github_service, offline_mode
from backend.services.analysis_service import analyze_repository_data


@pytest.fixture(autouse=True)
def reset_offline_state():
    offline_mode.reset()
    yield
    offline_mode.reset()


def _fail_connection(*args, **kwargs):
    raise requests.exceptions.ConnectionError("offline")


def _fail_timeout(*args, **kwargs):
    raise requests.exceptions.Timeout("offline")


def test_forced_mode_uses_fixture_without_network(monkeypatch):
    monkeypatch.setenv("GITHUB_OFFLINE_MODE", "always")
    offline_mode.begin_job()

    def fail_if_called(*args, **kwargs):
        raise AssertionError("forced offline mode must not use the network")

    monkeypatch.setattr(github_service.requests, "get", fail_if_called)

    data = github_service.github_get("/repos/octocat/Hello-World")

    assert data["name"] == "Hello-World"
    assert data["owner"]["login"] == "octocat"
    assert offline_mode.is_offline() is True


def test_auto_mode_falls_back_when_github_is_unreachable(monkeypatch):
    monkeypatch.setenv("GITHUB_OFFLINE_MODE", "auto")
    monkeypatch.setattr(github_service, "GITHUB_RETRY_ATTEMPTS", 1)
    monkeypatch.setattr(github_service.requests, "get", _fail_connection)

    offline_mode.begin_job()

    commits = github_service.github_get(
        "/repos/octocat/Hello-World/commits"
    )

    assert isinstance(commits, list)
    assert len(commits) == 8
    assert offline_mode.is_offline() is True


def test_auto_mode_falls_back_when_github_times_out(monkeypatch):
    monkeypatch.setenv("GITHUB_OFFLINE_MODE", "auto")
    monkeypatch.setattr(github_service, "GITHUB_RETRY_ATTEMPTS", 1)
    monkeypatch.setattr(github_service.requests, "get", _fail_timeout)

    offline_mode.begin_job()

    data = github_service.github_get("/repos/octocat/Hello-World")

    assert data["name"] == "Hello-World"
    assert offline_mode.is_offline() is True


def test_off_mode_keeps_the_original_network_error(monkeypatch):
    monkeypatch.setenv("GITHUB_OFFLINE_MODE", "off")
    monkeypatch.setattr(github_service, "GITHUB_RETRY_ATTEMPTS", 1)
    monkeypatch.setattr(github_service.requests, "get", _fail_connection)

    offline_mode.begin_job()

    with pytest.raises(Exception, match="Could not connect to GitHub"):
        github_service.github_get("/repos/octocat/Hello-World")


def test_forced_mode_rejects_repositories_without_fixtures(monkeypatch):
    monkeypatch.setenv("GITHUB_OFFLINE_MODE", "always")

    offline_mode.begin_job()

    with pytest.raises(Exception, match="No offline demo data"):
        github_service.github_get("/repos/unknown/example")


def test_offline_pipeline_produces_a_complete_report(monkeypatch):
    monkeypatch.setenv("GITHUB_OFFLINE_MODE", "always")

    offline_mode.begin_job()

    repository = github_service.get_repository_metadata(
        "octocat",
        "Hello-World"
    )
    commits = github_service.get_repository_commits(
        "octocat",
        "Hello-World"
    )
    issues = github_service.get_repository_issues(
        "octocat",
        "Hello-World"
    )
    pull_requests = github_service.get_repository_pull_requests(
        "octocat",
        "Hello-World"
    )
    contributors = github_service.get_repository_contributors(
        "octocat",
        "Hello-World"
    )
    files = github_service.get_repository_tree(
        "octocat",
        "Hello-World",
        repository["default_branch"]
    )

    result = analyze_repository_data(
        repository,
        commits,
        issues,
        pull_requests,
        contributors,
        files
    )

    analysis = result["analysis"]

    assert analysis["activity"]["total_commits"] == 8
    assert analysis["documentation"]["readme_present"] is True
    assert analysis["testing"]["testing_present"] is True
    assert analysis["security"]["scan_status"] == "completed"
    assert analysis["security"]["security_score"] == 10.0
    assert analysis["score"]["overall_score"] > 0
    assert analysis["recommendations"]["strengths"]
