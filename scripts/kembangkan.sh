#!/usr/bin/env bash
# Jalankan API dan tampilan untuk pengembangan. Ctrl+C menghentikan keduanya.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -d backend/.venv ]; then
  "${PYTHON:-python3}" -m venv backend/.venv
  backend/.venv/bin/pip install --quiet --requirement backend/requirements-dev.txt
fi
[ -d frontend/node_modules ] || npm --prefix frontend ci

# Diberi jeda, karena dua sinyal yang beruntun kadang membuat pengawas uvicorn macet.
trap 'sleep 1; kill 0' EXIT
export API="http://127.0.0.1:${PORT:-8000}"
(cd backend && .venv/bin/python -m uvicorn app.main:create_app --factory --reload --reload-dir app --port "${PORT:-8000}") &
npm --prefix frontend run dev -- --port "${PORT_WEB:-5173}"
