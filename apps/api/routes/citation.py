"""按坐标导出可复现引文（只读，公网演示模式保留）。"""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends

from apps.api.dependencies import Container, get_container
from apps.api.routes.passage import hit_from_passage
from core.domain.errors import EmptyQueryError
from core.services.citation import CitationContext, CitationStyle, format_citation

router = APIRouter(prefix="/api", tags=["citation"])


@router.get("/cite/{urn:path}")
def cite(
    urn: str,
    style: str = "plain",
    container: Container = Depends(get_container),
) -> dict[str, object]:
    try:
        chosen = CitationStyle(style)
    except ValueError as exc:
        raise EmptyQueryError(f"不支持的引文格式：{style}") from exc
    hit = hit_from_passage(container, urn)
    row = container.conn.execute(
        "SELECT edition_note, source_url FROM expressions WHERE expression_id=?",
        (hit.expression_id,),
    ).fetchone()
    ctx = CitationContext(
        hit=hit,
        edition_note=row["edition_note"] if row else "",
        source_url=row["source_url"] if row else "",
        accessed_on=datetime.now().strftime("%Y-%m-%d"),
    )
    return {"style": chosen.value, "text": format_citation(ctx, chosen)}
