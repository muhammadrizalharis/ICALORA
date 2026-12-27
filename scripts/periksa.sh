#!/usr/bin/env bash
# Jalankan semua pemeriksaan yang juga dijalankan CI. Pakai sebelum mengirim perubahan.
set -euo pipefail
cd "$(dirname "$0")/.."

python="$PWD/backend/.venv/bin/python"
[ -x "$python" ] || python=python3

(cd backend && "$python" -m pytest --quiet)
PYTHONPATH=backend "$python" scripts/tulis_api.py --periksa
npm --prefix frontend test --silent
npm --prefix frontend run build --silent
node --check contoh/bandingkan.mjs
for berkas in scripts/*.sh; do bash -n "$berkas"; done
echo "Semua pemeriksaan lulus."
