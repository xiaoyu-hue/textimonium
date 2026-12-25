"""本机维护路由：缺口回看、导入审计与重新导入。公网演示模式不注册本路由。"""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from apps.api.dependencies import Container, get_container
from core.services.gaps import (
    aggregate_gaps,
    build_topic_todo,
    covered_by_alias,
    render_gaps_csv,
    suggestion_for,
)
from scripts.ingest import main as run_ingest

router = APIRouter(prefix="/api", tags=["admin"])


def _summaries(container: Container, min_count: int, limit: int, sort: str):
    fold = container.normalizer.to_traditional
    records = container.corpus.list_all_gaps()
    items = aggregate_gaps(records, fold=fold, min_count=min_count, limit=limit)
    if sort == "recent":
        items = sorted(items, key=lambda s: (s.last_seen, s.count), reverse=True)
    aliases = container.corpus.list_topic_aliases()
    return records, items, aliases, fold


@router.get("/gaps")
def gaps(limit: int = 100, container: Container = Depends(get_container)) -> dict[str, object]:
    return {"items": container.corpus.list_gaps(limit=min(max(limit, 1), 500))}


@router.get("/gaps/summary")
def gaps_summary(
    min_count: int = Query(1, ge=1, le=10000),
    limit: int = Query(100, ge=1, le=500),
    sort: str = Query("count", pattern="^(count|recent)$"),
    container: Container = Depends(get_container),
) -> dict[str, object]:
    """FR-013：高频缺口、标引待办与导入审计，仅维护者本机可见。"""
    records, items, aliases, fold = _summaries(container, min_count, limit, sort)
    rows = [
        {
            **asdict(summary),
            "routes": list(summary.routes),
            "reasons": list(summary.reasons),
            "samples": list(summary.samples),
            "suggestion": suggestion_for(
                summary, covered_by_alias(summary.normalized_query, aliases, fold=fold)
            ),
        }
        for summary in items
    ]
    return {
        "sort": sort,
        "total_records": len(records),
        "total_unique": len({str(r["raw_query"]) for r in records}),
        "items": rows,
        "todo": build_topic_todo(items, aliases, fold=fold),
        "audits": container.corpus.list_ingest_audits(limit=50),
    }


@router.get("/gaps/export.csv")
def gaps_export_csv(
    min_count: int = Query(1, ge=1, le=10000),
    limit: int = Query(100, ge=1, le=500),
    sort: str = Query("count", pattern="^(count|recent)$"),
    container: Container = Depends(get_container),
) -> Response:
    """FR-013：按规范化查询聚合后导出 CSV。"""
    _, items, aliases, fold = _summaries(container, min_count, limit, sort)
    content = render_gaps_csv(items, aliases, fold=fold)
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="gap-summary.csv"'},
    )


@router.post("/admin/ingest")
def admin_ingest(container: Container = Depends(get_container)) -> dict[str, object]:
    """本机维护接口，执行与命令行一致的导入流程。"""
    run_ingest(["--db", str(container.db_path)])
    return {"status": "ok", "db": str(container.db_path)}
