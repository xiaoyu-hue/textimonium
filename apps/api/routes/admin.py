"""本机维护路由：缺口回看与重新导入。公网演示模式不注册本路由。"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from apps.api.dependencies import Container, get_container
from scripts.ingest import main as run_ingest

router = APIRouter(prefix="/api", tags=["admin"])


@router.get("/gaps")
def gaps(limit: int = 100, container: Container = Depends(get_container)) -> dict[str, object]:
    return {"items": container.corpus.list_gaps(limit=min(max(limit, 1), 500))}


@router.post("/admin/ingest")
def admin_ingest(container: Container = Depends(get_container)) -> dict[str, object]:
    """本机维护接口，执行与命令行一致的导入流程。"""
    run_ingest(["--db", str(container.db_path)])
    return {"status": "ok", "db": str(container.db_path)}
