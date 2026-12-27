"""Menjalankan laporan satu per satu di luar permintaan web, lalu menyimpan hasilnya."""
import asyncio
import logging

from sqlalchemy import select, update
from sqlalchemy.orm import Session, sessionmaker

from ..analysis import analyse
from ..analysis.isolated import Processes, TooSlow
from ..core.config import Settings
from ..core.database import now
from ..models import Document, Report, ReportDocument, Status
from .reports import summary

logger = logging.getLogger("icalora")


class Worker:
    def __init__(self, settings: Settings, sessions: sessionmaker[Session], interval: float = 0.5):
        self.settings, self.sessions, self.interval = settings, sessions, interval
        self.processes = Processes()

    def recover(self) -> None:
        """Laporan yang terputus tidak diulang sendiri: bila isinya yang membuat aplikasi mati, itu akan berulang."""
        with self.sessions.begin() as db:
            db.execute(
                update(Report).where(Report.status == Status.RUNNING)
                .values(status=Status.FAILED, error="Terputus karena aplikasi berhenti. Buat lagi laporannya.")
            )

    def _take(self) -> tuple[int, str, list[str], dict] | None:
        """Laporan terlama, satu per orang, supaya satu orang tidak memakai semua tempat."""
        with self.sessions.begin() as db:
            busy = select(Report.owner_id).where(Report.status == Status.RUNNING)
            report = db.scalar(
                select(Report).where(Report.status == Status.WAITING, Report.owner_id.not_in(busy))
                .order_by(Report.id).limit(1)
            )
            if report is None:
                return None
            report.status = Status.RUNNING
            texts = db.scalars(
                select(Document.body).join(ReportDocument).where(ReportDocument.report_id == report.id)
                .order_by(ReportDocument.position)
            )
            return report.id, report.kind, list(texts), report.options

    def step(self) -> bool:
        """Kerjakan satu laporan. False bila tidak ada yang menunggu."""
        task = self._take()
        if task is None:
            return False
        report_id, kind, texts, options = task
        seconds = self.settings.analysis_seconds
        try:
            result = self.processes.run(analyse, (kind, texts, options), seconds)
            values = {"status": Status.DONE, "result": result, "score": summary(kind, result)}
        except TooSlow:
            error = f"Dihentikan karena melewati {seconds} detik. Coba dokumen yang lebih pendek."
            values = {"status": Status.FAILED, "error": error}
        except Exception:
            if self.processes.stopping:
                return False
            logger.exception("laporan %s gagal", report_id)
            values = {"status": Status.FAILED, "error": "Analisis gagal. Coba lagi atau hubungi admin."}
        with self.sessions.begin() as db:
            db.execute(update(Report).where(Report.id == report_id).values(finished_at=now(), **values))
        return True

    async def loop(self) -> None:
        while not self.processes.stopping:
            try:
                worked = await asyncio.to_thread(self.step)
            except Exception:
                logger.exception("antrean laporan terganggu")
                worked = False
            if not worked:
                await asyncio.sleep(self.interval)
