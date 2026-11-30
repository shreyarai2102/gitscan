"""Offline demo data support.

GitScan normally reads everything from the live GitHub API. When GitHub cannot
be reached, the API can fall back to the JSON fixtures in ``backend/fixtures``
so the dashboard still works during an offline demo.

``GITHUB_OFFLINE_MODE`` controls the behaviour:

- ``off``    - never use fixtures (the original behaviour).
- ``auto``   - try GitHub first, then fall back for supported repositories when
               the connection fails.
- ``always`` - never call GitHub; always use the bundled fixtures.

The mode is read lazily so ``load_dotenv`` in ``github_service`` has already run
before the first call.
"""

import json
import os
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"

VALID_MODES = {"off", "auto", "always"}

# Module state is per job. Inline execution and the worker both run one job at
# a time, so a simple module-level flag is enough to keep a job consistent.
_offline = False
_live_success = False


_ENDPOINT_PATTERNS = (
    (re.compile(r"^/repos/([^/]+)/([^/]+)/commits$"), "commits"),
    (re.compile(r"^/repos/([^/]+)/([^/]+)/issues$"), "issues"),
    (re.compile(r"^/repos/([^/]+)/([^/]+)/pulls$"), "pull_requests"),
    (re.compile(r"^/repos/([^/]+)/([^/]+)/contributors$"), "contributors"),
    (re.compile(r"^/repos/([^/]+)/([^/]+)/git/trees/.+$"), "tree"),
    (re.compile(r"^/repos/([^/]+)/([^/]+)$"), "repository"),
)

_SAFE_COMPONENT = re.compile(r"^[A-Za-z0-9_.-]+$")


def mode() -> str:
    """Return the configured offline mode."""

    value = os.getenv("GITHUB_OFFLINE_MODE", "off").strip().lower()

    if value not in VALID_MODES:
        return "off"

    return value


def enabled() -> bool:
    return mode() != "off"


def forced() -> bool:
    return mode() == "always"


def is_offline() -> bool:
    return _offline


def begin_job() -> None:
    """Reset per-job state before an analysis starts."""

    global _offline, _live_success

    _offline = forced()
    _live_success = False


def reset() -> None:
    """Clear state. Used by tests."""

    global _offline, _live_success

    _offline = False
    _live_success = False


def record_live_success() -> None:
    global _live_success

    _live_success = True


def can_fallback() -> bool:
    """Only fall back when this job has not already used live data."""

    return enabled() and not _live_success


def mark_offline() -> None:
    global _offline

    _offline = True


def _safe_component(value: str) -> bool:
    return bool(value) and bool(_SAFE_COMPONENT.fullmatch(value)) and value not in {
        ".",
        "..",
    }


def _fixture_dir(owner: str, repository: str) -> Path | None:
    if not _safe_component(owner) or not _safe_component(repository):
        return None

    return FIXTURES_DIR / owner.lower() / repository.lower()


def has_fixture(owner: str, repository: str) -> bool:
    fixture_dir = _fixture_dir(owner, repository)

    return fixture_dir is not None and fixture_dir.is_dir()


def load_fixture(owner: str, repository: str, name: str):
    """Load one fixture file, or return None when it does not exist."""

    fixture_dir = _fixture_dir(owner, repository)

    if fixture_dir is None:
        return None

    path = fixture_dir / f"{name}.json"

    if not path.is_file():
        return None

    with path.open(encoding="utf-8") as fixture_file:
        return json.load(fixture_file)


def _parse_endpoint(endpoint: str):
    path = urlsplit(endpoint).path

    for pattern, fixture_name in _ENDPOINT_PATTERNS:
        match = pattern.match(path)

        if match is None:
            continue

        owner = unquote(match.group(1))
        repository = unquote(match.group(2))

        if not _safe_component(owner) or not _safe_component(repository):
            return None

        return owner, repository, fixture_name

    return None


def has_endpoint_fixture(endpoint: str) -> bool:
    """Check for a fixture without loading its contents."""

    parsed = _parse_endpoint(endpoint)

    if parsed is None:
        return False

    owner, repository, fixture_name = parsed
    fixture_dir = _fixture_dir(owner, repository)

    if fixture_dir is None or not fixture_dir.is_dir():
        return False

    return (fixture_dir / f"{fixture_name}.json").is_file()


def fixture_for_endpoint(endpoint: str):
    """Return fixture data matching a GitHub API endpoint, if available."""

    parsed = _parse_endpoint(endpoint)

    if parsed is None:
        return None

    owner, repository, fixture_name = parsed

    return load_fixture(owner, repository, fixture_name)


def should_use_fixtures(owner: str, repository: str) -> bool:
    """True when this job should skip GitHub for a supported repository."""

    return has_fixture(owner, repository) and (forced() or is_offline())
