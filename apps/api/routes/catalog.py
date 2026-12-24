"""探活与书目路由（只读，公网演示模式保留）。"""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from apps.api.dependencies import Container, get_container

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
