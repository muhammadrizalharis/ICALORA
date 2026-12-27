#!/usr/bin/env bash
# Bangun dan jalankan ICALORA dengan Docker. Pakai: ./scripts/mulai.sh [NAMA_ADMIN_PERTAMA]
set -euo pipefail
cd "$(dirname "$0")/.."

docker compose up --build --detach --wait
echo "Siap di http://localhost:${PORT:-8000}"
if [ $# -gt 0 ]; then docker compose exec icalora python -m app.cli buat-admin "$1" "$1"; fi
