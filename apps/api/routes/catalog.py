"""书目、缺口与导入维护路由。"""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from apps.api.dependencies import Container, get_container
from scripts.ingest import main as run_ingest

router = APIRouter(prefix="/api", tags=["catalog"])


@router.get("/health")
def health(container: Container = Depends(get_container)) -> dict[str, object]:
    passages = container.conn.execute("SELECT count(*) AS c FROM passages").fetchone()["c"]
    return {"status": "ok", "sqlite": sqlite3.sqlite_version, "passages": passages}


@router.get("/catalog")
def catalog(container: Container = Depends(get_container)) -> dict[str, object]:
    works = [
        dict(r)
        for r in container.conn.execute("SELECT * FROM works ORDER BY work_id").fetchall()
    ]
    expressions = [
        dict(r)
        for r in container.conn.execute("SELECT * FROM expressions ORDER BY expression_id").fetchall()
    ]
    return {"works": works, "expressions": expressions}


@router.get("/gaps")
def gaps(limit: int = 100, container: Container = Depends(get_container)) -> dict[str, object]:
    return {"items": container.corpus.list_gaps(limit=min(max(limit, 1), 500))}


@router.post("/admin/ingest")
def admin_ingest(container: Container = Depends(get_container)) -> dict[str, object]:
    """本机维护接口，执行与命令行一致的导入流程。"""
    run_ingest(["--db", str(container.db_path)])
    return {"status": "ok", "db": str(container.db_path)}
