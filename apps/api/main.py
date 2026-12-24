"""文证 FastAPI 应用。默认仅监听回环地址；公网演示模式由 scripts/serve_public.py 显式开启。"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from apps.api.dependencies import initialize
from apps.api.routes import admin, catalog, citation, passage, query
from core.domain.errors import DomainError

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_DB = ROOT / "textimonium.db"
WEB_DIST = ROOT / "apps" / "web" / "dist"


def create_app(db_path: str | Path = DEFAULT_DB, public_demo: bool = False) -> FastAPI:
    app = FastAPI(title="文证 / Textimonium", docs_url=None, redoc_url=None)
    app.state.db_path = str(db_path)
    app.state.public_demo = public_demo
    initialize(db_path)
    app.include_router(catalog.router)
    app.include_router(query.router)
    app.include_router(passage.router)
    app.include_router(citation.router)
    if not public_demo:
        app.include_router(admin.router)

    @app.exception_handler(DomainError)
    async def domain_error_handler(_request: Request, exc: DomainError) -> JSONResponse:
        status = 503 if exc.code == "E-006" else 404 if exc.code == "E-005" else 400
        return JSONResponse(
            status_code=status,
            content={"code": exc.code, "message": exc.message, "detail": exc.detail},
        )

    @app.api_route("/api/{rest:path}", methods=["POST", "PUT", "PATCH", "DELETE"])
    async def api_unknown_mutation(rest: str) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"code": "E-005", "message": "接口不存在", "detail": rest},
        )

    if WEB_DIST.exists():
        app.mount("/assets", StaticFiles(directory=WEB_DIST / "assets"), name="assets")

        @app.get("/{full_path:path}")
        async def serve_web(full_path: str):
            if full_path.startswith("api/"):
                return JSONResponse(
                    status_code=404,
                    content={"code": "E-005", "message": "接口不存在", "detail": full_path},
                )
            target = WEB_DIST / full_path
            if full_path and target.is_file():
                return FileResponse(target)
            return FileResponse(WEB_DIST / "index.html")

    return app


app = create_app()
