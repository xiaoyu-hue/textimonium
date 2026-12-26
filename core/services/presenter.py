"""证据构造、原本译本并置、冲突标注与拒答编排。"""

from __future__ import annotations

from core.domain.errors import InvalidUrnError
from core.domain.models import (
    EvidenceHit,
    Expression,
    ExpressionType,
    LicenseStatus,
    QueryResult,
    RefusalReason,
    RefusalResult,
    RouteType,
    Stance,
    TopicCoordinate,
    Verification,
)
from core.domain.urn import build_urn, parse_target_ref
from core.ports.corpus import CorpusRepository
from core.services.authorization import resolve_display
from core.services.query_router import RoutePlan
from core.services.verbatim import verify


def _make_hit(
    expression: Expression,
    logical_passage: str,
    body: str,
    quote: str,
    char_start: int,
    corpus: CorpusRepository,
    max_excerpt_chars: int = 80,
) -> EvidenceHit | None:
    verdict = verify(body, quote, char_start)
    if verdict.status is not Verification.VERBATIM_OK:
        return None
    policy = resolve_display(expression, max_excerpt_chars)
    if not policy.full:
        if policy.excerpt_chars == 0:
            return None
        quote = quote[: policy.excerpt_chars]
        verdict = verify(body, quote, char_start)
        if verdict.status is not Verification.VERBATIM_OK:
            return None
    work_urn = corpus.get_work_urn(expression.work_id)
    urn = build_urn(
        work_urn.namespace,
        work_urn.textgroup,
        work_urn.work,
        expression.expression_id,
        logical_passage,
        verdict.abs_start,
        verdict.abs_end,
    )
    work_title = corpus.get_work_title(expression.work_id)
    return EvidenceHit(
        urn=urn,
        expression_id=expression.expression_id,
        expression_type=expression.expression_type,
        language=expression.language,
        license_status=expression.license_status,
        quote=quote,
        char_start=verdict.abs_start,
        char_end=verdict.abs_end,
        work_title=work_title,
        translator=expression.translator,
        license_evidence=expression.license_evidence,
    )


def _attach_counterparts(
    hit: EvidenceHit, corpus: CorpusRepository, seen: set[str], max_excerpt_chars: int
) -> None:
    hit_expression = corpus.get_expression(hit.expression_id)
    if hit_expression is None:
        return
    for passage in corpus.get_counterparts(
        hit.urn.logical_passage, hit.expression_id, hit_expression.work_id
    ):
        expression = corpus.get_expression(passage.expression_id)
        if expression is None:
            continue
        counterpart = _make_hit(
            expression,
            passage.logical_passage,
            passage.body,
            passage.body,
            passage.char_start,
            corpus,
            max_excerpt_chars,
        )
        if counterpart is not None and counterpart.urn not in seen:
            hit.counterparts.append(counterpart)
            seen.add(counterpart.urn)


def _dedupe(hits: list[EvidenceHit]) -> list[EvidenceHit]:
    seen: set[str] = set()
    result: list[EvidenceHit] = []
    for hit in hits:
        if str(hit.urn) not in seen:
            seen.add(str(hit.urn))
            result.append(hit)
    return result


def _from_topics(
    topics: list[TopicCoordinate], corpus: CorpusRepository, max_excerpt_chars: int
) -> tuple[list[EvidenceHit], list[EvidenceHit]]:
    support: list[EvidenceHit] = []
    oppose: list[EvidenceHit] = []
    neutral: list[EvidenceHit] = []
    for topic in topics:
        # target_ref 形如 expression_id:1.2.3
        try:
            expr_id, logical = parse_target_ref(topic.target_ref)
        except InvalidUrnError:
            continue
        expression = corpus.get_expression(expr_id)
        if expression is None:
            continue
        passage = corpus.get_passage_by_logical(expr_id, logical)
        if passage is None:
            continue
        hit = _make_hit(
            expression,
            passage.logical_passage,
            passage.body,
            passage.body,
            passage.char_start,
            corpus,
            max_excerpt_chars,
        )
        if hit is None:
            continue
        _attach_counterparts(hit, corpus, {str(hit.urn)}, max_excerpt_chars)
        if topic.stance is Stance.SUPPORT:
            support.append(hit)
        elif topic.stance is Stance.OPPOSE:
            oppose.append(hit)
        else:
            neutral.append(hit)
    return support + neutral, oppose


def present(
    plan: RoutePlan,
    corpus: CorpusRepository,
    max_excerpt_chars: int = 80,
    record_gaps: bool = True,
) -> QueryResult | RefusalResult:
    """把路由候选转换为可展示证据或拒答结果。"""
    groups: list[tuple[str, list[EvidenceHit]]] = []
    conflict_note: str | None = None
    seen: set[str] = set()

    for route in plan.routes:
        if route in (RouteType.CONCEPT, RouteType.STANCE):
            neutral_or_support, oppose = _from_topics(plan.topics, corpus, max_excerpt_chars)
            if route is RouteType.STANCE:
                if neutral_or_support and oppose:
                    conflict_note = "说法冲突"
                    groups.append(("support", _dedupe(neutral_or_support)))
                    groups.append(("oppose", _dedupe(oppose)))
                elif neutral_or_support or oppose:
                    conflict_note = "库中仅检索到单方原文"
                    groups.append(
                        (route.value, _dedupe(neutral_or_support + oppose))
                    )
            elif neutral_or_support:
                groups.append((route.value, _dedupe(neutral_or_support)))
        elif route is RouteType.FRAGMENT:
            hits: list[EvidenceHit] = []
            for candidate in plan.fragments:
                expression = corpus.get_expression(candidate.expression_id)
                if expression is None:
                    continue
                hit = _make_hit(
                    expression,
                    candidate.logical_passage,
                    candidate.body,
                    plan.fragment_query or plan.raw_query,
                    candidate.char_start,
                    corpus,
                    max_excerpt_chars,
                )
                if hit is not None:
                    _attach_counterparts(hit, corpus, {str(hit.urn)}, max_excerpt_chars)
                    hits.append(hit)
            if hits:
                groups.append((route.value, _dedupe(hits)))

    # 可选本地路由（V0.3）的候选已由 hit_from_passage 逐字校验与授权门控，
    # 作为独立分组并置，不改写常规三路结果，不生成说明文字。
    if plan.extra_hits:
        extra = _dedupe(list(plan.extra_hits))
        if extra:
            groups.append(("router", extra))

    groups = [(name, hs) for name, hs in groups if hs]
    if not groups:
        reason = (
            RefusalReason.DEGRADED_NO_HIT
            if plan.degraded
            else RefusalReason.NO_VERBATIM_EVIDENCE
        )
        if record_gaps:
            corpus.record_gap(
                plan.raw_query, ",".join(r.value for r in plan.routes), reason.value
            )
        return RefusalResult(reason=reason, message="库中无原文可引", gap_recorded=record_gaps)

    return QueryResult(
        status="ok",
        degraded=plan.degraded,
        groups=groups,
        conflict_note=conflict_note,
    )
