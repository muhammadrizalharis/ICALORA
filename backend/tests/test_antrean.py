import multiprocessing
import os
import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.analysis.isolated import Processes, TooSlow
from app.models import Report


def test_slow_work_is_really_stopped():
    started = time.perf_counter()
    with pytest.raises(TooSlow):
        Processes().run(time.sleep, (30,), 0.5)
    assert time.perf_counter() - started < 5
    assert multiprocessing.active_children() == []


def test_work_that_dies_or_fails_is_reported():
    with pytest.raises(EOFError):
        Processes().run(os._exit, (1,), 10)
    with pytest.raises(EOFError):
        Processes().run(int, ("bukan angka",), 10)


def test_report_that_takes_too_long_fails_politely(app, ani, monkeypatch):
    object.__setattr__(app.state.settings, "analysis_seconds", 0.001)
    report = ani.report("style", ani.write("satu dua tiga"))
    assert report["status"] == "failed" and "melewati" in report["error"] and report["result"] is None
    assert ani.get("/api/health").status_code == 200


def test_one_person_does_not_take_every_place(app, ani, budi, paused):
    mine, theirs = ani.write("a b"), budi.write("c d")
    order = [client.post("/api/reports/style", json={"document_id": d}).json()["id"]
             for client, d in ((ani, mine), (ani, mine), (budi, theirs))]
    take = app.state.worker._take
    assert [take()[0], take()[0], take()] == [order[0], order[2], None]


def test_interrupted_reports_are_marked_after_a_restart(make_app):
    first = make_app()
    with TestClient(first), first.state.sessions.begin() as db:
        from app.models import User
        db.add(User(id=1, username="ani", name="Ani", password_hash=""))
        db.flush()
        db.add(Report(owner_id=1, kind="style", title="Lama", options={}, status="running"))
    second = make_app()
    with TestClient(second), second.state.sessions() as db:
        report = db.scalar(select(Report))
        assert report.status == "failed" and "Terputus" in report.error


def test_stopping_does_not_wait_for_long_work():
    processes = Processes()
    processes.stop()
    started = time.perf_counter()
    with pytest.raises(EOFError):
        processes.run(time.sleep, (30,), 30)
    assert time.perf_counter() - started < 5
