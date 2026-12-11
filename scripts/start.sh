#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
exec .venv/bin/python -m uvicorn app.main:app --host "${EDU_HOST:-127.0.0.1}" --port "${EDU_PORT:-8000}"
