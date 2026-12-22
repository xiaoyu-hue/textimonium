"""段落与上下文路由。"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from apps.api.dependencies import Container, get_container
from apps.api.schemas import serialize_hit
from core.domain.errors import PassageNotFoundError
from core.domain.models import EvidenceHit, Verification
from core.domain.urn import build_urn, parse_urn
from core.services.authorization import resolve_display

router = APIRouter(prefix="/api", tags=["passage"])


def _hit_from_passage(container: Container, raw_urn: str) -> EvidenceHit:
    urn = parse_urn(raw_urn)
    expression = container.corpus.get_expression(urn.version)
    passage = container.corpus.get_passage_by_logical(urn.version, urn.logical_passage)
    if expression is None or passage is None:
        raise PassageNotFoundError(raw_urn)
    policy = resolve_display(expression)
    quote = passage.body
    if urn.char_start is not None and urn.char_end is not None:
        offset = urn.char_start - passage.char_start
        quote = passage.body[offset : offset + (urn.char_end - urn.char_start)]
    if not policy.full:
        quote = quote[: policy.excerpt_chars]
    return EvidenceHit(
        urn=build_urn(
            urn.namespace,
            urn.textgroup,
            urn.work,
            urn.version,
            urn.logical_passage,
            passage.char_start,
            passage.char_start + len(quote),
        ),
        expression_id=expression.expression_id,
        expression_type=expression.expression_type,
        language=expression.language,
        license_status=expression.license_status,
        quote=quote,
        char_start=passage.char_start,
        char_end=passage.char_start + len(quote),
        work_title=container.corpus.get_work_title(expression.work_id),
        translator=expression.translator,
        license_evidence=expression.license_evidence,
        verification=Verification.VERBATIM_OK,
    )


@router.get("/passages/{urn:path}")
def get_passage(
    urn: str,
    container: Container = Depends(get_container),
) -> dict[str, object]:
    hit = _hit_from_passage(container, urn)
    data = serialize_hit(hit)
    counterparts: list[dict[str, object]] = []
    for p in container.corpus.get_counterparts(hit.urn.logical_passage, hit.expression_id):
        expression = container.corpus.get_expression(p.expression_id)
        if expression is None:
            continue
        policy = resolve_display(expression)
        if not policy.full and policy.excerpt_chars == 0:
            continue
        quote = p.body if policy.full else p.body[: policy.excerpt_chars]
        counterparts.append(
            serialize_hit(
                EvidenceHit(
                    urn=build_urn(
                        hit.urn.namespace,
                        hit.urn.textgroup,
                        hit.urn.work,
                        p.expression_id,
                        p.logical_passage,
                        p.char_start,
                        p.char_start + len(quote),
                    ),
                    expression_id=expression.expression_id,
                    expression_type=expression.expression_type,
                    language=expression.language,
                    license_status=expression.license_status,
                    quote=quote,
                    char_start=p.char_start,
                    char_end=p.char_start + len(quote),
                    work_title=container.corpus.get_work_title(expression.work_id),
                    translator=expression.translator,
                    license_evidence=expression.license_evidence,
                    verification=Verification.VERBATIM_OK,
                ),
                True,
            )
        )
    data["counterparts"] = counterparts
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
