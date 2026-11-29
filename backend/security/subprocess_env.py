"""Build a minimal environment for scanner subprocesses.

Scanners must not inherit DATABASE_URL, GITHUB_TOKEN or Supabase keys from
the API process. Only networking and locale variables they legitimately
need are passed through.
"""

import os


_ALLOWED_KEYS = (
    "PATH",
    "HOME",
    "USERPROFILE",
    "SYSTEMROOT",
    "TEMP",
    "TMP",
    "TMPDIR",
    "LANG",
    "LC_ALL",
    "PYTHONIOENCODING",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "NO_PROXY",
    "SSL_CERT_FILE",
    "REQUESTS_CA_BUNDLE",
)


def scanner_environment() -> dict[str, str]:
    """Return a scrubbed copy of the environment for scanner subprocesses."""

    return {
        key: os.environ[key]
        for key in _ALLOWED_KEYS
        if key in os.environ
    }
