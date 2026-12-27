"""Menulis laporan sebagai Markdown atau HTML. Semua teks dari pengguna dinetralkan lebih dulu."""
import re
from html import escape

from ..models import Document, Kind, Report
from .reports import number

MAX_SHOWN = 700
REMINDERS = {
    Kind.COMPARE: "Angka kemiripan adalah hasil hitungan, bukan bukti plagiarisme. Bacalah potongannya sebelum "
                  "mengambil kesimpulan.",
    Kind.CITATIONS: "Yang diperiksa hanya kecocokan di dalam dokumen. Apakah sebuah rujukan benar-benar ada tidak "
                    "diperiksa.",
    Kind.STYLE: "Statistik ini menggambarkan tulisan, bukan menilai mutunya atau menebak siapa yang menulis.",
}
STYLES = {"apa": "APA (nama, tahun)", "number": "nomor [1]"}
STATUSES = {"ok": "Ada", "missing": "Tidak ada pasangannya", "ambiguous": "Lebih dari satu"}

# Bentuk antara yang sama untuk Markdown dan HTML: judul bagian (str), atau tabel (kepala, baris).
Block = str | tuple[list[str], list[list[str]]]


def _cut(text: str) -> str:
    text = " ".join(text.split())
    return text[:MAX_SHOWN] + "…" if len(text) > MAX_SHOWN else text


def _compare(report: Report, documents: list[Document]) -> list[Block]:
    result, options = report.result, report.options
    names = {"skip_quotes": "kutipan", "skip_references": "daftar pustaka"}
    left_out = [name for option, name in names.items() if options[option]]
    blocks: list[Block] = ["Ringkasan", (["Ukuran", "Nilai"], [
        ["Sama persis dengan salah satu pembanding", f"{number(result['percent'])}%"],
        ["Kata yang sama", f"{result['same_words']} dari {result['counted_words']} kata yang dihitung"],
        ["Potongan terpendek yang dicari", f"{options['min_words']} kata"],
        ["Tidak ikut dihitung", ", ".join(left_out) or "tidak ada"],
    ])]
    for i, pair in enumerate(result["pairs"], 1):
        blocks += [f"Pembanding {i}: {documents[i].title}", (["Ukuran", "Nilai"], [
            ["Bagian dokumen yang diperiksa yang sama persis", f"{number(pair['percent'])}%"],
            ["Bagian pembanding yang sama persis", f"{number(pair['other_percent'])}%"],
            ["Rangkaian tiga kata yang sama", f"{number(pair['shingles'])}%"],
            ["Kemiripan kosakata (TF-IDF)", f"{number(pair['vocabulary'])}%"],
        ])]
        blocks += ["Potongan yang sama", (["No.", "Kata", documents[0].title, documents[i].title], [
            [str(n), str(count), _cut(documents[0].body[a:b]), _cut(documents[i].body[c:d])]
            for n, (a, b, c, d, count) in enumerate(pair["passages"], 1)
        ])]
    return blocks


def _citations(report: Report, _documents: list[Document]) -> list[Block]:
    result, totals = report.result, report.result["totals"]
    return [
        "Ringkasan", (["Ukuran", "Nilai"], [
            ["Gaya", STYLES[result["style"]]],
            ["Sitasi di dalam teks", str(totals["citations"])],
            ["Sitasi tanpa pasangan", str(totals["unmatched"])],
            ["Butir daftar pustaka", str(totals["entries"])],
            ["Butir yang tidak pernah disitasi", str(totals["uncited"])],
            ["Butir yang tidak lengkap", str(totals["incomplete"])],
        ]),
        "Sitasi di dalam teks", (["Sitasi", "Jumlah", "Di daftar pustaka", "Catatan"], [
            [c["label"], str(c["count"]), STATUSES[c["status"]], c["note"]] for c in result["citations"]
        ]),
        "Daftar pustaka", (["No.", "Butir", "Disitasi", "Belum ditulis"], [
            [str(i), e["text"], str(e["cited"]), ", ".join(e["missing"]) or "–"]
            for i, e in enumerate(result["entries"], 1)
        ]),
    ]


def _style(report: Report, _documents: list[Document]) -> list[Block]:
    result = report.result
    if not result["words"]:
        return ["Tidak ada kata di luar daftar pustaka"]
    return [
        "Ringkasan", (["Ukuran", "Nilai"], [
            ["Kata", str(result["words"])], ["Kalimat", str(result["sentences"])],
            ["Paragraf", str(result["paragraphs"])],
            ["Kata per kalimat (rata-rata)", number(result["sentence_mean"])],
            ["Kata panjang (lebih dari 6 huruf)", f"{number(result['long_words'])}%"],
            ["Keragaman kata (MATTR)", f"{result['variety']:.2f}".replace(".", ",")],
            ["LIX", number(result["lix"])],
        ]),
        "Kalimat terpanjang", (["Kata", "Kalimat"], [[str(n), text] for n, text in result["longest_sentences"]]),
        "Kata tersering", (["Kata", "Jumlah"], [[word, str(n)] for word, n in result["top_words"]]),
        "Rangkaian tiga kata yang berulang", (["Rangkaian", "Jumlah"], [[p, str(n)] for p, n in result["phrases"]]),
    ]


def _blocks(report: Report, documents: list[Document]) -> tuple[str, list[Block]]:
    write = {Kind.COMPARE: _compare, Kind.CITATIONS: _citations, Kind.STYLE: _style}[report.kind]
    about = f"Dokumen yang diperiksa: {documents[0].title}. Dibuat {report.created_at:%d-%m-%Y %H:%M} UTC."
    found = write(report, documents)
    # Bagian yang tabelnya kosong tidak perlu ditulis.
    empty = {i for i, block in enumerate(found) if not isinstance(block, str) and not block[1]}
    return about, [block for i, block in enumerate(found) if i not in empty and i + 1 not in empty]


def _md(text: str) -> str:
    """Tanda Markdown di dalam teks pengguna ditampilkan apa adanya, dan HTML tidak bisa ikut masuk."""
    text = " ".join(text.split()).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_\[\]|~$#])", r"\\\1", text)


def to_markdown(report: Report, documents: list[Document]) -> str:
    about, blocks = _blocks(report, documents)
    lines = [f"# {_md(report.title)}", "", _md(about), "", f"> {REMINDERS[report.kind]}", ""]
    for block in blocks:
        if isinstance(block, str):
            lines += [f"## {_md(block)}", ""]
        else:
            head, rows = block
            lines += [f"| {' | '.join(map(_md, cells))} |" for cells in (head, *rows)] + [""]
            lines.insert(len(lines) - 1 - len(rows), "|" + "---|" * len(head))
    return "\n".join(lines)


CSS = """body{font:16px/1.6 system-ui,sans-serif;max-width:70rem;margin:2rem auto;padding:0 1rem;color:#1e293b}
h1{color:#4338ca}table{border-collapse:collapse;width:100%;margin:0 0 1.5rem}
th,td{border:1px solid #cbd5e1;padding:.4rem .6rem;min-width:3.5rem;text-align:left;vertical-align:top;overflow-wrap:anywhere}
th{background:#eef2ff}.ingat{border-left:4px solid #0891b2;padding:.5rem 1rem;background:#ecfeff}"""


def to_html(report: Report, documents: list[Document]) -> str:
    about, blocks = _blocks(report, documents)
    title, parts = escape(report.title), []
    for block in blocks:
        if isinstance(block, str):
            parts.append(f"<h2>{escape(block)}</h2>")
        else:
            head, rows = block
            body = "".join("<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>" for row in rows)
            parts.append(f"<table><tr>{''.join(f'<th>{escape(cell)}</th>' for cell in head)}</tr>{body}</table>")
    # Berkas ini dibuka di luar aplikasi, jadi larangan menjalankan skripnya ditulis juga di dalamnya.
    return f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><title>{title}</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width"><style>{CSS}</style></head>
<body><h1>{title}</h1><p>{escape(about)}</p><p class="ingat">{REMINDERS[report.kind]}</p>
{"".join(parts)}
</body></html>
"""
