#!/bin/sh
set -eu

# Wait for the database before running schema creation and starting uvicorn.
python -m backend.wait_for_db

if [ "${SKIP_CREATE_TABLES:-false}" != "true" ]; then
    python -m backend.database.create_tables
fi

exec "$@"
