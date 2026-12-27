"""Membuat, membuka, mengunduh, dan menghapus laporan. Setiap orang hanya melihat miliknya, termasuk admin."""
from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import delete, select

from ..models import Kind, Report, Status, User
from ..schemas.report import CitationsIn, CompareIn, PairDetail, ReportDetail, ReportOut, SingleIn, Used
from ..services import export, reports
from .deps import CurrentUser, Db

router = APIRouter(prefix="/api/reports", tags=["laporan"])
TYPES = {"md": "text/markdown", "html": "text/html"}


def _find(db: Db, user: User, report_id: int, finished: bool = False) -> Report:
    report = db.scalar(select(Report).where(Report.id == report_id, Report.owner_id == user.id))
    if report is None or (finished and report.status != Status.DONE):
        raise HTTPException(404, "Laporan tidak ditemukan.")
    return report


def _create(db: Db, user: User, kind: Kind, document_ids: list[int], options: dict) -> Report:
    try:
        return reports.create(db, user, kind, document_ids, options)
    except reports.ReportError as error:
        raise HTTPException(422, str(error)) from None


@router.get("", response_model=list[ReportOut])
def list_reports(db: Db, user: CurrentUser, kind: Kind | None = None,
                 before: int | None = Query(None, ge=1), limit: int = Query(20, ge=1, le=100)):
    query = select(Report).where(Report.owner_id == user.id).order_by(Report.id.desc()).limit(limit)
    if kind:
        query = query.where(Report.kind == kind)
    if before:
        query = query.where(Report.id < before)
    return db.scalars(query).all()


@router.post("/compare", response_model=ReportOut, status_code=201)
def compare(data: CompareIn, db: Db, user: CurrentUser):
    options = data.model_dump(exclude={"document_id", "others"})
    return _create(db, user, Kind.COMPARE, [data.document_id, *data.others], options)


@router.post("/citations", response_model=ReportOut, status_code=201)
def citations(data: CitationsIn, db: Db, user: CurrentUser):
    return _create(db, user, Kind.CITATIONS, [data.document_id], {"style": data.style})


@router.post("/style", response_model=ReportOut, status_code=201)
def style(data: SingleIn, db: Db, user: CurrentUser):
    return _create(db, user, Kind.STYLE, [data.document_id], {})


@router.get("/{report_id}", response_model=ReportDetail)
def detail(report_id: int, db: Db, user: CurrentUser) -> dict:
    report = _find(db, user, report_id)
    result = report.result
    if result and report.kind == Kind.COMPARE:
        # Letak potongan hanya berguna bersama teksnya, dan itu dikirim oleh jalur `pairs`.
        result = {**result, "pairs": [{k: v for k, v in p.items() if k != "passages"} for p in result["pairs"]]}
    used = [Used.model_validate(document) for document in reports.documents(db, report.id)]
    fields = ReportOut.model_validate(report).model_dump()
    return {**fields, "options": report.options, "documents": used, "result": result}


@router.get("/{report_id}/pairs/{pair}", response_model=PairDetail)
def pair_detail(report_id: int, pair: int, db: Db, user: CurrentUser) -> dict:
    report = _find(db, user, report_id, finished=True)
    if report.kind != Kind.COMPARE or not 0 <= pair < len(report.result["pairs"]):
        raise HTTPException(404, "Laporan tidak ditemukan.")
    return reports.side_by_side(report, reports.documents(db, report.id), pair)


@router.get("/{report_id}/download")
def download(report_id: int, db: Db, user: CurrentUser, format: Literal["md", "html"] = "html") -> Response:
    report = _find(db, user, report_id, finished=True)
    write = export.to_html if format == "html" else export.to_markdown
    return Response(
        write(report, reports.documents(db, report.id)), media_type=f"{TYPES[format]}; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="laporan-{report.id}.{format}"'},
    )


@router.delete("/{report_id}", status_code=204)
def delete_report(report_id: int, db: Db, user: CurrentUser):
    db.execute(delete(Report).where(Report.id == _find(db, user, report_id).id))
