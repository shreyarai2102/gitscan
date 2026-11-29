"""In-process rate limiting for expensive public endpoints."""

import os
import threading
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


MAX_REQUESTS = _env_int("RATE_LIMIT_REQUESTS", 3)
WINDOW_SECONDS = _env_int("RATE_LIMIT_WINDOW_SECONDS", 3600)

_lock = threading.Lock()
_calls = defaultdict(deque)


def enforce_rate_limit(request: Request) -> None:
    """Reject callers that exceed the configured request window.

    Behind the RunPod proxy every browser shares the proxy IP, so this acts
    as a global cap while the pod is running. That is intentional: scans
    consume credits and a single worker can only run one at a time.
    """

    client = request.client.host if request.client else "unknown"
    now = time.monotonic()

    with _lock:
        history = _calls[client]

        while history and now - history[0] >= WINDOW_SECONDS:
            history.popleft()

        if len(history) >= MAX_REQUESTS:
            raise HTTPException(
                status_code=429,
                detail="Too many analysis requests. Try again later."
            )

        history.append(now)

        if len(_calls) > 1000:
            for address in [key for key, calls in _calls.items() if not calls]:
                del _calls[address]
