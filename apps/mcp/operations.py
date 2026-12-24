"""MCP 只读工具实现：全部复用内核证据链（INV-1 / INV-3 / INV-4）。"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from apps.mcp.context import EvidenceContext, serialize_hit, serialize_result
from core.domain.errors import PassageNotFoundError
from core.domain.models import EvidenceHit, Verification
from core.domain.urn import build_urn, parse_urn
from core.services.authorization import resolve_display
from core.services.citation import CitationContext, CitationStyle, format_citation
from core.services.passage import hit_from_passage
from core.services.presenter import present
from core.services.query_router import plan_query
from core.services.verbatim import verify


def catalog(ctx: EvidenceContext, args: dict[str, Any]) -> dict[str, Any]:
    works = ctx.conn.execute(
        "SELECT work_id, canonical_title, author FROM works ORDER BY work_id"
    ).fetchall()
    expressions = [
        {
            "expression_id": e.expression_id,
            "work_id": e.work_id,
            "expression_type": e.expression_type.value,
            "language": e.language,
            "translator": e.translator,
            "license_status": e.license_status.value,
            "license_evidence": e.license_evidence,
        }
        for e in ctx.corpus.list_expressions()
    ]
    return {
        "works": [dict(w) for w in works],
        "expressions": expressions,
        "policy": "仅展示 INV-4 授权允许的版本；无逐字命中一律拒答",
    }


def query(ctx: EvidenceContext, args: dict[str, Any]) -> dict[str, Any]:
    plan = plan_query(
        args["question"], ctx.topics, ctx.retriever, ctx.corpus,
        limit_per_route=args.get("limit_per_route", 10), normalizer=ctx.normalizer,
    )
    return serialize_result(present(plan, ctx.corpus, record_gaps=True))


def verify_quote(ctx: EvidenceContext, args: dict[str, Any]) -> dict[str, Any]:
    quote = args["quote"]
    limit = args.get("limit", 20)
    expr_filter = args.get("expression_id")
    logical_filter = args.get("logical_passage")
    matches: list[dict[str, Any]] = []
    scanned = 0
    for expr in ctx.corpus.list_expressions():
        if expr_filter and expr.expression_id != expr_filter:
            continue
        policy = resolve_display(expr)
        if not policy.full and policy.excerpt_chars == 0:
            continue
        logicals = (
            [logical_filter]
            if logical_filter
            else ctx.corpus.list_logical_passages(expr.expression_id)
        )
        for logical in logicals:
            passage = ctx.corpus.get_passage_by_logical(expr.expression_id, logical)
            if passage is None:
                continue
            scanned += 1
            body = passage.body if policy.full else passage.body[: policy.excerpt_chars]
            verdict = verify(body, quote, passage.char_start)
            if verdict.status is not Verification.VERBATIM_OK:
                continue
            work_urn = ctx.corpus.get_work_urn(expr.work_id)
            matches.append(
                serialize_hit(
                    EvidenceHit(
                        urn=build_urn(
                            work_urn.namespace, work_urn.textgroup, work_urn.work,
                            expr.expression_id, passage.logical_passage,
                            verdict.abs_start, verdict.abs_end,
                        ),
                        expression_id=expr.expression_id,
                        expression_type=expr.expression_type,
                        language=expr.language,
                        license_status=expr.license_status,
                        quote=quote,
                        char_start=verdict.abs_start,
                        char_end=verdict.abs_end,
                        work_title=ctx.corpus.get_work_title(expr.work_id),
                        translator=expr.translator,
                        license_evidence=expr.license_evidence,
                        verification=Verification.VERBATIM_OK,
                    ),
                    True,
                )
            )
            if len(matches) >= limit:
                return {"status": "verified", "matches": matches, "scanned_passages": scanned}
    if not matches:
        ctx.corpus.record_gap(quote, "verify_quote", "no_verbatim_match")
        return {
            "status": "refusal",
            "message": "库中无原文可引",
            "matches": [],
            "scanned_passages": scanned,
            "gap_recorded": True,
        }
    return {"status": "verified", "matches": matches, "scanned_passages": scanned}


def resolve_urn(ctx: EvidenceContext, args: dict[str, Any]) -> dict[str, Any]:
    hit = hit_from_passage(ctx.corpus, args["urn"])
    data = serialize_hit(hit)
    work_id = ctx.corpus.get_expression(hit.expression_id).work_id
    counterparts: list[dict[str, Any]] = []
    for p in ctx.corpus.get_counterparts(hit.urn.logical_passage, hit.expression_id, work_id):
        cp_expr = ctx.corpus.get_expression(p.expression_id)
        if cp_expr is None:
            continue
        policy = resolve_display(cp_expr)
        if not policy.full and policy.excerpt_chars == 0:
            continue
        quote = p.body if policy.full else p.body[: policy.excerpt_chars]
        work_urn = ctx.corpus.get_work_urn(cp_expr.work_id)
        counterparts.append(
            serialize_hit(
                EvidenceHit(
                    urn=build_urn(
                        work_urn.namespace, work_urn.textgroup, work_urn.work,
                        p.expression_id, p.logical_passage,
                        p.char_start, p.char_start + len(quote),
                    ),
                    expression_id=cp_expr.expression_id,
                    expression_type=cp_expr.expression_type,
                    language=cp_expr.language,
                    license_status=cp_expr.license_status,
                    quote=quote,
                    char_start=p.char_start,
                    char_end=p.char_start + len(quote),
                    work_title=ctx.corpus.get_work_title(cp_expr.work_id),
                    translator=cp_expr.translator,
                    license_evidence=cp_expr.license_evidence,
                    verification=Verification.VERBATIM_OK,
                ),
                True,
            )
        )
    data["counterparts"] = counterparts
    return data


def get_context(ctx: EvidenceContext, args: dict[str, Any]) -> dict[str, Any]:
    parsed = parse_urn(args["urn"])
    items = ctx.corpus.get_context(parsed.version, parsed.logical_passage)
    if not items:
        raise PassageNotFoundError(args["urn"])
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


def cite(ctx: EvidenceContext, args: dict[str, Any]) -> dict[str, Any]:
    style = CitationStyle(args.get("style", "plain"))
    hit = hit_from_passage(ctx.corpus, args["urn"])
    row = ctx.conn.execute(
        "SELECT edition_note, source_url FROM expressions WHERE expression_id=?",
        (hit.expression_id,),
    ).fetchone()
    citation_ctx = CitationContext(
        hit=hit,
        edition_note=row["edition_note"] if row else "",
        source_url=row["source_url"] if row else "",
        accessed_on=datetime.now().strftime("%Y-%m-%d"),
    )
    return {
        "style": style.value,
        "text": format_citation(citation_ctx, style),
        "urn": str(hit.urn),
        "license_status": hit.license_status.value,
    }


DISPATCH = {
    "catalog": catalog,
    "query": query,
    "verify_quote": verify_quote,
    "resolve_urn": resolve_urn,
    "get_context": get_context,
    "cite": cite,
}
