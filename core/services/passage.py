"""按 CTS URN 回读并逐字校验段落（INV-1 / INV-4）。

纯内核服务：仅依赖端口与领域对象，供本机 API 与本机 MCP 共享同一条证据链。
"""

from __future__ import annotations

from core.domain.errors import DomainInvariantError, InvalidUrnError, PassageNotFoundError
from core.domain.models import EvidenceHit, Verification
from core.domain.urn import build_urn, parse_urn
from core.ports.corpus import CorpusRepository
from core.services.authorization import resolve_display
from core.services.verbatim import verify


def hit_from_passage(corpus: CorpusRepository, raw_urn: str) -> EvidenceHit:
    """从 URN 回读段落，经逐字校验后重建精确坐标。"""
    urn = parse_urn(raw_urn)
    expression = corpus.get_expression(urn.version)
    passage = corpus.get_passage_by_logical(urn.version, urn.logical_passage)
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
    return EvidenceHit(
        urn=build_urn(
            urn.namespace,
            urn.textgroup,
            urn.work,
            urn.version,
            urn.logical_passage,
            verdict.abs_start,
            verdict.abs_end,
        ),
        expression_id=expression.expression_id,
        expression_type=expression.expression_type,
        language=expression.language,
        license_status=expression.license_status,
        quote=quote,
        char_start=verdict.abs_start,
        char_end=verdict.abs_end,
        work_title=corpus.get_work_title(expression.work_id),
        translator=expression.translator,
        license_evidence=expression.license_evidence,
        verification=Verification.VERBATIM_OK,
    )


def counterpart_hits(corpus: CorpusRepository, hit: EvidenceHit) -> list[EvidenceHit]:
    """按同一作品与逻辑坐标回读对勘版本，逐条过逐字校验闸门。"""
    expression = corpus.get_expression(hit.expression_id)
    if expression is None:
        return []
    result: list[EvidenceHit] = []
    for passage in corpus.get_counterparts(
        hit.urn.logical_passage, hit.expression_id, expression.work_id
    ):
        cp_expr = corpus.get_expression(passage.expression_id)
        if cp_expr is None:
            continue
        policy = resolve_display(cp_expr)
        if not policy.full and policy.excerpt_chars == 0:
            continue
        quote = passage.body if policy.full else passage.body[: policy.excerpt_chars]
        verdict = verify(passage.body, quote, passage.char_start)
        if verdict.status is not Verification.VERBATIM_OK:
            raise DomainInvariantError("对勘段落未通过逐字校验")
        work_urn = corpus.get_work_urn(cp_expr.work_id)
        result.append(
            EvidenceHit(
                urn=build_urn(
                    work_urn.namespace,
                    work_urn.textgroup,
                    work_urn.work,
                    cp_expr.expression_id,
                    passage.logical_passage,
                    verdict.abs_start,
                    verdict.abs_end,
                ),
                expression_id=cp_expr.expression_id,
                expression_type=cp_expr.expression_type,
                language=cp_expr.language,
                license_status=cp_expr.license_status,
                quote=quote,
                char_start=verdict.abs_start,
                char_end=verdict.abs_end,
                work_title=corpus.get_work_title(cp_expr.work_id),
                translator=cp_expr.translator,
                license_evidence=cp_expr.license_evidence,
                verification=Verification.VERBATIM_OK,
            )
        )
    return result
