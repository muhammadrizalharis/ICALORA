#!/usr/bin/env bash
# Salin basis data tanpa menghentikan aplikasi. Pakai: ./scripts/cadangkan.sh [FOLDER]
set -euo pipefail
cd "$(dirname "$0")/.."

umask 077
berkas="${1:-cadangan}/icalora-$(date +%Y%m%d-%H%M%S).db"
mkdir -p "$(dirname "$berkas")"
docker compose exec -T icalora python -m app.cli cadangkan >"$berkas.sementara"
mv "$berkas.sementara" "$berkas"
echo "Tersimpan: $berkas"
