"""Block until the configured database accepts connections."""

import os
import sys
import time

from sqlalchemy import text

from backend.database.database import engine


def wait_for_database() -> bool:
    attempts = int(os.getenv("DB_WAIT_ATTEMPTS", "30"))
    delay = float(os.getenv("DB_WAIT_DELAY", "2"))

    for attempt in range(1, attempts + 1):
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return True

        except Exception as error:
            # Do not print the exception: it may contain connection details.
            print(
                f"Database not ready ({attempt}/{attempts}): "
                f"{type(error).__name__}",
                flush=True,
            )
            time.sleep(delay)

    print(
        f"Database unavailable after {attempts} attempts.",
        file=sys.stderr,
        flush=True,
    )
    return False


if __name__ == "__main__":
    raise SystemExit(0 if wait_for_database() else 1)
