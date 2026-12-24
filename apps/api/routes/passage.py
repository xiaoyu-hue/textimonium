"""段落与上下文路由。"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from apps.api.dependencies import Container, get_container
from apps.api.schemas import serialize_hit
from core.domain.errors import DomainInvariantError, InvalidUrnError, PassageNotFoundError
from core.domain.models import EvidenceHit, Verification
from core.domain.urn import build_urn, parse_urn
from core.services.authorization import resolve_display
from core.services.verbatim import verify

router = APIRouter(prefix="/api", tags=["passage"])


def hit_from_passage(container: Container, raw_urn: str) -> EvidenceHit:
    urn = parse_urn(raw_urn)
    expression = container.corpus.get_expression(urn.version)
    passage = container.corpus.get_passage_by_logical(urn.version, urn.logical_passage)
    if expression is None or passage is None:
        raise PassageNotFoundError(raw_urn)
    policy = resolve_display(expression)
    quote = passage.body
    if urn.char_start is not None and urn.char_end is not None:
        if not (
            passage.char_start <= urn.char_start
            and urn.char_start < urn.char_end <= passage.char_end
        ):
            raise InvalidUrnError(f"字符偏移超出段落范围：{raw_urn}")
        offset = urn.char_start - passage.char_start
        quote = passage.body[offset : offset + (urn.char_end - urn.char_start)]
    if not policy.full:
        quote = quote[: policy.excerpt_chars]
    verdict = verify(passage.body, quote, passage.char_start)
    if verdict.status is not Verification.VERBATIM_OK:
        raise DomainInvariantError("段落回读未通过逐字校验")
    abs_start = verdict.abs_start
    abs_end = verdict.abs_end
    return EvidenceHit(
        urn=build_urn(
            urn.namespace,
            urn.textgroup,
            urn.work,
            urn.version,
            urn.logical_passage,
            abs_start,
            abs_end,
        ),
        expression_id=expression.expression_id,
        expression_type=expression.expression_type,
        language=expression.language,
        license_status=expression.license_status,
        quote=quote,
        char_start=abs_start,
        char_end=abs_end,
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
    hit = hit_from_passage(container, urn)
    data = serialize_hit(hit)
    counterparts: list[dict[str, object]] = []
    work_id = container.corpus.get_expression(hit.expression_id).work_id
    for p in container.corpus.get_counterparts(
        hit.urn.logical_passage, hit.expression_id, work_id
    ):
        cp_expr = container.corpus.get_expression(p.expression_id)
        if cp_expr is None:
            continue
        policy = resolve_display(cp_expr)
        if not policy.full and policy.excerpt_chars == 0:
            continue
        quote = p.body if policy.full else p.body[: policy.excerpt_chars]
        work_urn = container.corpus.get_work_urn(cp_expr.work_id)
        counterparts.append(
            serialize_hit(
                EvidenceHit(
                    urn=build_urn(
                        work_urn.namespace,
                        work_urn.textgroup,
                        work_urn.work,
                        p.expression_id,
                        p.logical_passage,
                        p.char_start,
                        p.char_start + len(quote),
                    ),
                    expression_id=cp_expr.expression_id,
                    expression_type=cp_expr.expression_type,
                    language=cp_expr.language,
                    license_status=cp_expr.license_status,
                    quote=quote,
                    char_start=p.char_start,
                    char_end=p.char_start + len(quote),
                    work_title=container.corpus.get_work_title(cp_expr.work_id),
                    translator=cp_expr.translator,
                    license_evidence=cp_expr.license_evidence,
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
