"""Pemeriksaan yang berlaku untuk semua permintaan."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

MAX_BODY = 64 * 1024
# Hanya jalur ini yang menerima teks panjang. Batas per dokumen yang sebenarnya diatur admin.
LARGE_BODY = {"/api/documents": 1200 * 1024, "/api/documents/upload": 512 * 1024}
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; "
                               "base-uri 'none'; form-action 'self'; object-src 'none'",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Permissions-Policy": "camera=(), geolocation=(), microphone=()",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}


def _refusal(request: Request) -> JSONResponse | None:
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return None
    # Situs lain tidak bisa menambahkan header ini tanpa izin CORS, dan CORS tidak dibuka.
    if request.headers.get("x-requested-with") != "icalora":
        return JSONResponse({"detail": "Permintaan ditolak."}, 403)
    # Tanpa Content-Length dan tanpa Transfer-Encoding berarti permintaannya memang tidak berisi.
    length = request.headers.get("content-length", "0")
    if "transfer-encoding" in request.headers or not length.isdecimal():
        return JSONResponse({"detail": "Ukuran permintaan tidak diketahui."}, 411)
    if int(length) > LARGE_BODY.get(request.url.path, MAX_BODY):
        return JSONResponse({"detail": "Permintaan terlalu besar."}, 413)
    return None


def install(app: FastAPI, allowed_hosts: tuple[str, ...]) -> None:
    @app.middleware("http")
    async def guard(request: Request, call_next):
        response = _refusal(request) or await call_next(request)
        for name, value in HEADERS.items():
            response.headers[name] = value
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(_request: Request, error: RequestValidationError) -> JSONResponse:
        # Isian yang salah tidak ikut dikirim balik, karena bisa berupa kata sandi atau seluruh dokumen.
        return JSONResponse({"detail": [{k: e[k] for k in ("loc", "msg", "type")} for e in error.errors()]}, 422)

    # Mencegah DNS rebinding: situs lain yang mengarahkan domainnya ke 127.0.0.1 akan ditolak.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=list(allowed_hosts))
