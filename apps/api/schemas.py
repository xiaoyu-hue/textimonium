"""API 请求与响应模型。"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from core.domain.models import EvidenceHit, QueryResult, RefusalResult, RouteType


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    include_routes: list[RouteType] = Field(
        default_factory=lambda: [RouteType.CONCEPT, RouteType.FRAGMENT, RouteType.STANCE]
    )
    limit_per_route: int = Field(default=10, ge=1, le=50)


def serialize_hit(hit: EvidenceHit, nested: bool = False) -> dict[str, Any]:
    data: dict[str, Any] = {
        "urn": str(hit.urn),
        "logical_passage": hit.urn.logical_passage,
        "expression_id": hit.expression_id,
        "expression_type": hit.expression_type.value,
        "language": hit.language,
        "license_status": hit.license_status.value,
        "work_title": hit.work_title,
        "translator": hit.translator,
        "license_evidence": hit.license_evidence,
        "quote": hit.quote,
        "char_start": hit.char_start,
        "char_end": hit.char_end,
        "verification": hit.verification.value,
    }
    if not nested:
        data["counterparts"] = [serialize_hit(c, True) for c in hit.counterparts]
    return data


def serialize_result(result: QueryResult | RefusalResult) -> dict[str, Any]:
    if isinstance(result, RefusalResult):
        return {
            "status": "refusal",
            "reason": result.reason.value,
            "message": result.message,
            "gap_recorded": result.gap_recorded,
        }
    return {
        "status": result.status,
        "degraded": result.degraded,
        "groups": [
            {"route": name, "hits": [serialize_hit(h) for h in hits]}
            for name, hits in result.groups
        ],
        "conflict_note": result.conflict_note,
    }
