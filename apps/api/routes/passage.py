"""段落与上下文路由。"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from apps.api.dependencies import Container, get_container
from apps.api.schemas import serialize_hit
from core.domain.errors import PassageNotFoundError
from core.domain.models import EvidenceHit
from core.domain.urn import parse_urn
from core.services.chapter import parent_scope
from core.services.passage import counterpart_hits, hit_from_passage as core_hit_from_passage

router = APIRouter(prefix="/api", tags=["passage"])


def hit_from_passage(container: Container, raw_urn: str) -> EvidenceHit:
    return core_hit_from_passage(container.corpus, raw_urn)


@router.get("/passages/{urn:path}")
def get_passage(
    urn: str,
    container: Container = Depends(get_container),
) -> dict[str, object]:
    hit = hit_from_passage(container, urn)
    data = serialize_hit(hit)
    data["counterparts"] = [
        serialize_hit(cp, True) for cp in counterpart_hits(container.corpus, hit)
    ]
    return data


@router.get("/context/{urn:path}")
def get_context(
    urn: str,
    container: Container = Depends(get_container),
) -> dict[str, object]:
    parsed = parse_urn(urn)
    items = container.corpus.get_context(parsed.version, parsed.logical_passage)
    if not items:
        raise PassageNotFoundError(urn)
    return {
        "expression_id": parsed.version,
        "logical_passage": parsed.logical_passage,
        "scope": parent_scope(parsed.logical_passage),
        "highlight": {"start": parsed.char_start, "end": parsed.char_end},
        "passages": [
            {
                "logical_passage": p.logical_passage,
                "body": p.body,
                "char_start": p.char_start,
                "char_end": p.char_end,
            }
            for p in items
        ],
    }
