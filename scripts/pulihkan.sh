#!/usr/bin/env bash
# Ganti basis data dengan sebuah cadangan. Pakai: ./scripts/pulihkan.sh cadangan/icalora-....db
set -euo pipefail
cd "$(dirname "$0")/.."

berkas="$(realpath "${1:?Tulis berkas cadangannya}")"
read -rp "Semua data sekarang akan diganti dengan $berkas. Lanjutkan? (ya/tidak) " jawab
[ "$jawab" = ya ] || exit 1

./scripts/cadangkan.sh
docker compose stop icalora
trap 'docker compose start icalora' EXIT
docker compose run --rm --no-deps -T icalora python -m app.cli pulihkan <"$berkas"
