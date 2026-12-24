"""可复现引文导出。

所有引文文本只取自已通过 INV-1 逐字校验的 EvidenceHit.quote，
并附完整 CTS URN、版本/译者与底本来源，保证读者可独立回查。
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from core.domain.errors import DomainInvariantError
from core.domain.models import EvidenceHit, ExpressionType


class CitationStyle(str, Enum):
    PLAIN = "plain"
    GBT7714 = "gbt7714"
    BIBTEX = "bibtex"
    MARKDOWN = "markdown"


@dataclass(frozen=True)
class CitationContext:
    hit: EvidenceHit
    edition_note: str = ""
    source_url: str = ""
    accessed_on: str = ""


def _work_label(ctx: CitationContext) -> str:
    hit = ctx.hit
    title = hit.work_title or hit.urn.work
    chapter = hit.urn.logical_passage
    if hit.translator:
        return f"{title}（{hit.translator} 译），{chapter}"
    return f"{title}，{chapter}"


def _source_note(ctx: CitationContext) -> str:
    parts = [p for p in (ctx.edition_note, ctx.source_url) if p]
    return "；底本：".join(parts) if parts else ""


def _gbt7714(ctx: CitationContext) -> str:
    hit = ctx.hit
    author = hit.work_title or hit.urn.work
    if hit.translator:
        author = f"{author}（{hit.translator} 译）"
    edition = ctx.edition_note or "公版电子文本"
    accessed = f"[{ctx.accessed_on}]" if ctx.accessed_on else ""
    url = f". {ctx.source_url}" if ctx.source_url else ""
    return (
        f"{author}. {hit.work_title or hit.urn.work}: {hit.urn.logical_passage}[EB/OL]. "
        f"{edition}{accessed}{url}. "
        f"URN: {hit.urn}."
    )


def _bibtex(ctx: CitationContext) -> str:
    hit = ctx.hit
    key = "".join(c if c.isalnum() else "_" for c in str(hit.urn))[:60]
    kind = "translation" if hit.expression_type is ExpressionType.TRANSLATION else "original"
    lines = [
        f"@misc{{{key},",
        f"  author = {{{hit.work_title or hit.urn.work}}},",
        f"  title = {{{hit.work_title or hit.urn.work}, {hit.urn.logical_passage}}},",
        f"  howpublished = {{{ctx.edition_note or '公版电子文本'}}},",
        f"  note = {{URN: {hit.urn}; expression: {hit.expression_id}; type: {kind}}},",
    ]
    if ctx.source_url:
        lines.append(f"  url = {{{ctx.source_url}}},")
    if ctx.accessed_on:
        lines.append(f"  urldate = {{{ctx.accessed_on}}},")
    lines.append("}")
    return "\n".join(lines)


def format_citation(ctx: CitationContext, style: CitationStyle) -> str:
    """按指定格式输出可回查引文；不修改、不摘要 hit.quote。"""
    hit = ctx.hit
    if not hit.quote:
        raise DomainInvariantError("空引文不得导出")
    urn = str(hit.urn)
    source = _source_note(ctx)
    source_part = f"；{source}" if source else ""
    if style is CitationStyle.PLAIN:
        return f"{_work_label(ctx)}：「{hit.quote}」（{urn}{source_part}）"
    if style is CitationStyle.MARKDOWN:
        return f"> {hit.quote}\n>\n> ——{_work_label(ctx)}（{urn}{source_part}）"
    if style is CitationStyle.GBT7714:
        return _gbt7714(ctx)
    if style is CitationStyle.BIBTEX:
        return _bibtex(ctx)
    raise DomainInvariantError(f"不支持的引文格式：{style}")
