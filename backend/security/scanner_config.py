import os
import shutil
from pathlib import Path


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {"1", "true", "yes", "on"}


SCANNER_TIMEOUT = _env_int("SCANNER_TIMEOUT", 120)

# CodeQL needs a longer analysis window than the other scanners.
CODEQL_CREATE_TIMEOUT = _env_int("CODEQL_CREATE_TIMEOUT", 180)
CODEQL_ANALYZE_TIMEOUT = _env_int("CODEQL_ANALYZE_TIMEOUT", 600)

CODEQL_RAM_MB = _env_int("CODEQL_RAM_MB", 4096)
CODEQL_THREADS = _env_int("CODEQL_THREADS", 2)

# The slim image ships without CodeQL.
CODEQL_ENABLED = _env_bool("ENABLE_CODEQL", False)

MAX_FINDINGS = _env_int("MAX_FINDINGS", 500)

EXCLUDED_DIRECTORIES = [
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".tox",
    "node_modules",
    "site-packages",
    "dist",
    "build",
    "coverage",
    ".next"
]

# Convenience locations for local development. Containers set the
# CODEQL_EXE and GITLEAKS_EXE environment variables instead.
_DEV_CODEQL_FALLBACKS = (
    "/opt/codeql/codeql",
    str(Path.home() / "codeql" / "codeql"),
    r"D:\tools\codeql-win64\codeql\codeql.exe",
)


def _first_existing(candidates) -> Path | None:
    for candidate in candidates:
        if not candidate:
            continue

        path = Path(candidate).expanduser()

        if path.exists():
            return path

    return None


def resolve_codeql_executable() -> Path | None:
    """Locate the CodeQL CLI from the environment, PATH or known layouts."""

    configured = os.getenv("CODEQL_EXE", "").strip()

    if configured:
        path = Path(configured).expanduser()
        return path if path.exists() else None

    found = shutil.which("codeql")

    if found:
        return Path(found)

    return _first_existing(_DEV_CODEQL_FALLBACKS)


def _version_key(path: Path) -> tuple:
    parts = path.parts[-3].split(".")
    return tuple(int(part) if part.isdigit() else 0 for part in parts)


def resolve_codeql_query_suite(codeql_exe: Path | None) -> Path | None:
    """Locate the Python security query suite shipped with CodeQL."""

    configured = os.getenv("CODEQL_QUERY_SUITE", "").strip()

    if configured:
        path = Path(configured).expanduser()
        return path if path.exists() else None

    if codeql_exe is None:
        return None

    # Older CodeQL bundles stored suites under the CLI's qlpacks directory.
    qlpacks = codeql_exe.parent / "qlpacks" / "codeql" / "python-queries"

    # Current CLI bundles download query packs into the user's CodeQL cache.
    installed_packs = (
        Path.home() / ".codeql" / "packages" / "codeql" / "python-queries"
    )

    matches = sorted(
        [
            *qlpacks.glob("*/codeql-suites/python-security-extended.qls"),
            *installed_packs.glob(
                "*/codeql-suites/python-security-extended.qls"
            ),
        ],
        key=_version_key
    )

    if not matches:
        return None

    return matches[-1]


def resolve_gitleaks_executable() -> Path | None:
    """Locate the Gitleaks binary from the environment or PATH."""

    configured = os.getenv("GITLEAKS_EXE", "").strip()

    if configured:
        path = Path(configured).expanduser()
        return path if path.exists() else None

    found = shutil.which("gitleaks")

    if found:
        return Path(found)

    return _first_existing([
        "/usr/local/bin/gitleaks",
        "/usr/bin/gitleaks",
        str(Path.home() / "gitleaks" / "gitleaks"),
    ])
