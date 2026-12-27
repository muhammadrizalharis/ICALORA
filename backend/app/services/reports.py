"""Membuat laporan, meringkas hasilnya, dan memotong teks menjadi bagian yang ditandai."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..analysis.text import quotes, references
from ..models import Document, Kind, Report, ReportDocument, Status, User, get_policy

NAMES = {Kind.COMPARE: "Perbandingan", Kind.CITATIONS: "Sitasi", Kind.STYLE: "Gaya tulis"}


class ReportError(ValueError):
    """Pesannya aman ditampilkan ke pengguna."""


def create(db: Session, user: User, kind: Kind, document_ids: list[int], options: dict) -> Report:
    """`document_ids` diawali dokumen yang diperiksa."""
    if len(set(document_ids)) < len(document_ids):
        raise ReportError("Satu dokumen tidak bisa dibandingkan dengan dirinya sendiri.")
    found = db.execute(
        select(Document.id, Document.title).where(Document.id.in_(document_ids), Document.owner_id == user.id)
    ).all()
    if len(found) < len(document_ids):
        raise ReportError("Dokumen tidak ditemukan.")
    policy, mine = get_policy(db), select(func.count()).where(Report.owner_id == user.id)
    if db.scalar(mine) >= policy.max_reports:
        raise ReportError(f"Laporan Anda sudah {policy.max_reports}. Hapus yang tidak dipakai.")
    if db.scalar(mine.where(Report.status == Status.WAITING)) >= policy.max_waiting:
        raise ReportError("Masih banyak laporan yang menunggu. Coba lagi sebentar lagi.")
    title = f"{NAMES[kind]}: {dict(map(tuple, found))[document_ids[0]]}"
    report = Report(owner_id=user.id, kind=kind, title=title, options=options)
    db.add(report)
    db.flush()
    db.add_all(ReportDocument(report_id=report.id, position=i, document_id=d) for i, d in enumerate(document_ids))
    return report


def documents(db: Session, report_id: int) -> list[Document]:
    return list(db.scalars(
        select(Document).join(ReportDocument).where(ReportDocument.report_id == report_id)
        .order_by(ReportDocument.position)
    ))


def number(value: float) -> str:
    return f"{value:.1f}".replace(".", ",").removesuffix(",0")


def summary(kind: str, result: dict) -> str:
    """Ringkasan satu baris untuk daftar laporan."""
    if kind == Kind.COMPARE:
        return f"{number(result['percent'])}% sama persis"
    if kind == Kind.CITATIONS:
        totals = result["totals"]
        return f"{totals['unmatched']} tanpa pasangan, {totals['incomplete']} tidak lengkap"
    if not result["words"]:
        return "Tidak ada kata di luar daftar pustaka"
    return f"{result['words']} kata, LIX {number(result['lix'])}"


def skipped(text: str, options: dict) -> list[tuple[int, int]]:
    """Kutipan dan daftar pustaka yang tidak ikut dihitung pada dokumen yang diperiksa."""
    listed = references(text) if options["skip_references"] else None
    found = [tuple(span) for span in quotes(text)] if options["skip_quotes"] else []
    return found + [(listed[0].start, listed[1].end)] if listed else found


def pieces(text: str, marks: list[tuple[int, int, int]], left_out: list[tuple[int, int]] = ()) -> list[dict]:
    """Potong teks menjadi bagian berurutan. `marks` berisi (awal, akhir, nomor potongan) dan boleh tumpang tindih."""
    spans = sorted([(start, end, n, False) for start, end, n in marks] + [(s, e, None, True) for s, e in left_out])
    found, at = [], 0
    for start, end, match, is_skipped in spans:
        start = max(start, at)
        if start >= end:
            continue
        if start > at:
            found.append({"text": text[at:start], "match": None, "skipped": False})
        found.append({"text": text[start:end], "match": match, "skipped": is_skipped})
        at = end
    if at < len(text):
        found.append({"text": text[at:], "match": None, "skipped": False})
    return found


def side_by_side(report: Report, texts: list[Document], pair: int) -> dict:
    """Teks yang diperiksa dan pembanding ke-`pair`, dengan nomor potongan yang sama di kedua sisi."""
    passages = list(enumerate(report.result["pairs"][pair]["passages"], 1))
    left, right = texts[0].body, texts[pair + 1].body
    return {
        "left": pieces(left, [(p[0], p[1], n) for n, p in passages], skipped(left, report.options)),
        "right": pieces(right, [(p[2], p[3], n) for n, p in passages]),
    }
