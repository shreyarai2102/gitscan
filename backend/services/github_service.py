import os
from pathlib import Path
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

GITHUB_API_URL = "https://api.github.com"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def github_get(endpoint: str):
    url = f"{GITHUB_API_URL}{endpoint}"

    headers = {
        "Accept": "application/vnd.github+json"
    }

    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.Timeout:
        raise Exception("GitHub API request timed out")

    except requests.exceptions.ConnectionError:
        raise Exception("Could not connect to GitHub")

    except requests.exceptions.HTTPError:

        if response.status_code == 404:
            raise Exception("Repository not found")

        if response.status_code == 403:
            raise Exception("GitHub API rate limit exceeded")

        raise Exception(
            f"GitHub API returned status {response.status_code}"
        )


def get_repository(owner: str, repository: str):
    endpoint = f"/repos/{quote(owner, safe='')}/{quote(repository, safe='')}"

    return github_get(endpoint)


def get_repository_metadata(owner: str, repository: str):
    data = get_repository(owner, repository)

    return {
        "name": data.get("name"),
        "owner": data.get("owner", {}).get("login"),
        "description": data.get("description"),
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
        "open_issues": data.get("open_issues_count"),
        "language": data.get("language"),
        "license": (
            data.get("license", {}).get("spdx_id")
            if data.get("license")
            else None
        ),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
        "default_branch": data.get("default_branch"),
        "private": data.get("private", True),
    }
def get_repository_commits(owner: str, repository: str):
    endpoint = f"/repos/{quote(owner, safe='')}/{quote(repository, safe='')}/commits"

    return github_get(endpoint)
def get_repository_issues(owner: str, repository: str):
    endpoint = f"/repos/{quote(owner, safe='')}/{quote(repository, safe='')}/issues"

    return github_get(endpoint)
#github api function
def get_repository_pull_requests(owner: str, repository: str):
    return github_get(
        f"/repos/{quote(owner, safe='')}/{quote(repository, safe='')}/pulls?state=all"
    )

    return github_get(endpoint)
def get_repository_contributors(owner: str, repository: str):
    endpoint = f"/repos/{quote(owner, safe='')}/{quote(repository, safe='')}/contributors"

    return github_get(endpoint)
#GitHub repository tree API
def get_repository_tree(owner: str, repository: str, branch: str):
    endpoint = (
        f"/repos/{quote(owner, safe='')}/{quote(repository, safe='')}/git/trees/"
        f"{quote(branch, safe='')}?recursive=1"
    )

    data = github_get(endpoint)

    return data.get("tree", [])