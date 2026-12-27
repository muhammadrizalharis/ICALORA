"""Merakit aplikasi."""
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import sessionmaker

from .api import admin, auth, documents, reports, system
from .core import middleware
from .core.config import Settings, load
from .core.database import make_engine, prepare
from .core.security import Limiter
from .services.worker import Worker

STATIC = Path(__file__).resolve().parents[1] / "static"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load()
    engine = make_engine(settings.database_url)
    sessions = sessionmaker(engine, expire_on_commit=False)
    worker = Worker(settings, sessions)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        prepare(engine)
        worker.recover()
        runners = [asyncio.create_task(worker.loop()) for _ in range(settings.parallel)]
        yield
        worker.processes.stop()
        for runner in runners:
            runner.cancel()
        await asyncio.gather(*runners, return_exceptions=True)
        engine.dispose()

    app = FastAPI(title="ICALORA", version="1.0.0", lifespan=lifespan,
                  docs_url=None, redoc_url=None, openapi_url="/api/openapi.json")
    app.state.settings, app.state.sessions, app.state.worker = settings, sessions, worker
    app.state.login_limiter = Limiter(limit=5, seconds=15 * 60)
    # Lebih longgar: satu alamat bisa dipakai banyak orang, misalnya satu kelas atau di balik proksi.
    app.state.address_limiter = Limiter(limit=50, seconds=15 * 60)
    app.state.register_limiter = Limiter(limit=10, seconds=60 * 60)
    middleware.install(app, settings.allowed_hosts)
    for module in (system, auth, documents, reports, admin):
        app.include_router(module.router)
    if STATIC.is_dir():
        app.mount("/", StaticFiles(directory=STATIC, html=True))
    return app
