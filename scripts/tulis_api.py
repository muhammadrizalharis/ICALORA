"""Tulis docs/API.md dari kode, supaya dokumentasinya tidak pernah tertinggal.

    PYTHONPATH=backend python scripts/tulis_api.py            menulis
    PYTHONPATH=backend python scripts/tulis_api.py --periksa  gagal bila berkasnya sudah usang
"""
import sys
from pathlib import Path

from app.core.config import Settings
from app.main import create_app

BERKAS = Path(__file__).resolve().parents[1] / "docs" / "API.md"
PEMBUKA = """# API

> Berkas ini dibuat otomatis oleh `scripts/tulis_api.py`. Jangan disunting langsung.

- Semua jalur selain bertanda 🔓 butuh cookie sesi dari `POST /api/auth/login`.
- Permintaan selain `GET` wajib menyertakan header `X-Requested-With: icalora`.
- Kesalahan dikirim sebagai `{"detail": "pesan"}`. Bentuk lengkapnya tersedia di `/api/openapi.json` 🔓.
- "Tidak ada" dan "milik orang lain" dijawab sama, yaitu 404.
- Contoh pemakaian ada di `contoh/bandingkan.mjs`.
"""
TERBUKA = {"/api/health", "/api/auth/config", "/api/auth/login", "/api/auth/register"}


def tipe(skema: dict, komponen: dict) -> str:
    if "$ref" in skema:
        return tipe(komponen[skema["$ref"].rsplit("/", 1)[-1]], komponen)
    if "anyOf" in skema:
        return " atau ".join(tipe(s, komponen) for s in skema["anyOf"])
    if "enum" in skema:
        return ", ".join(f"`{v}`" for v in skema["enum"])
    tanda = {"minimum": "≥ {:g}", "maximum": "≤ {:g}", "maxLength": "paling banyak {} huruf",
             "minItems": "paling sedikit {} isi", "maxItems": "paling banyak {} isi"}
    batas = [teks.format(skema[kunci]) for kunci, teks in tanda.items() if kunci in skema]
    dasar = {"string": "teks", "integer": "bilangan", "number": "angka", "boolean": "ya/tidak", "null": "kosong",
             "array": "daftar"}.get(skema.get("type", ""), skema.get("type", "bebas"))
    if "items" in skema:
        dasar += f" {tipe(skema['items'], komponen)}"
    return f"{dasar} ({', '.join(batas)})" if batas else dasar


def isi_permintaan(op: dict, komponen: dict) -> list[tuple[str, dict, bool]]:
    if "requestBody" not in op:
        return []
    [(jenis, isi)] = op["requestBody"]["content"].items()
    if jenis != "application/json":
        return [("(isi permintaan)", {"type": f"berkas mentah, `{jenis}`"}, True)]
    skema = komponen[isi["schema"]["$ref"].rsplit("/", 1)[-1]]
    return [(nama, s, nama in skema.get("required", [])) for nama, s in skema["properties"].items()]


def bagian(jalur: str, metode: str, op: dict, komponen: dict) -> str:
    baris = [f"### `{metode.upper()} {jalur}`{' 🔓' if jalur in TERBUKA else ''}", ""]
    if "description" in op:
        baris += [op["description"], ""]
    isian = [(p["name"], p["schema"], p.get("required", False)) for p in op.get("parameters", []) if p["in"] == "query"]
    isian += isi_permintaan(op, komponen)
    if isian:
        baris += ["| Isian | Bentuk | Wajib |", "|---|---|---|"]
        baris += [f"| `{n}` | {tipe(s, komponen)} | {'ya' if wajib else 'tidak'} |" for n, s, wajib in isian] + [""]
    return "\n".join(baris)


def susun() -> str:
    skema = create_app(Settings(database_url="sqlite://")).openapi()
    komponen, kelompok = skema["components"]["schemas"], {}
    for jalur, isi in skema["paths"].items():
        for metode, op in isi.items():
            kelompok.setdefault(op["tags"][0], []).append(bagian(jalur, metode, op, komponen))
    return "\n".join([PEMBUKA, *(f"## {nama.capitalize()}\n\n" + "\n".join(b) for nama, b in kelompok.items())])


def main() -> int:
    isi = susun()
    if "--periksa" in sys.argv:
        if BERKAS.read_text(encoding="utf-8") != isi:
            print("docs/API.md sudah usang. Jalankan scripts/tulis_api.py.", file=sys.stderr)
            return 1
        return 0
    BERKAS.write_text(isi, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
