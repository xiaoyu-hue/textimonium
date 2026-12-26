"""全自动缺口→受控词表候选派生（纯确定性函数，零人工、零模型、零外联）。

派生条目只作为检索候选词，必须逐字出现在已授权正文中；不新增主题坐标、
不判定立场、不生成引文，展示仍由逐字校验闸门与授权门控裁定（INV-1 / INV-4）。
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from hashlib import sha256

from core.services.gaps import aggregate_gaps, covered_by_alias
from core.services.vocabulary import ControlledEntry, normalize_term, strip_question_suffix

_CJK = range(0x3400, 0xA000)


def _has_cjk(text: str) -> bool:
    return any(ord(ch) in _CJK for ch in text)


def derive_auto_entries(
    gaps: Iterable[dict[str, object]],
    passages: Iterable[tuple[str, str]],
    existing_aliases: Iterable[str],
    *,
    fold: Callable[[str], str] | None = None,
    min_gap_count: int = 2,
    min_corpus_hits: int = 2,
    max_entries: int = 30,
) -> list[ControlledEntry]:
    """从高频缺口自动派生词表条目，仅保留授权正文中逐字出现过的字面。"""
    summaries = aggregate_gaps(gaps, fold=fold, min_count=min_gap_count, limit=200)
    aliases = list(existing_aliases)
    bodies = [body for _, body in passages]
    entries: list[ControlledEntry] = []
    seen: set[str] = set()

    for summary in summaries:
        stem = strip_question_suffix(summary.normalized_query)
        if not (2 <= len(stem) <= 12) or not _has_cjk(stem) or stem.isdigit():
            continue
        if covered_by_alias(stem, aliases, fold=fold):
            continue
        # 匹配键统一异体字后，取正文实际字面作为候选词，避免引入正文不存在的写法
        key = normalize_term(stem, fold)
        literal = stem if any(stem in body for body in bodies) else None
        if literal is None:
            literal = _find_literal(bodies, key, fold)
        if literal is None:
            continue
        hits = sum(body.count(literal) for body in bodies)
        if hits < min_corpus_hits:
            continue
        if literal in seen:
            continue
        seen.add(literal)
        entries.append(
            ControlledEntry(
                entry_id=f"auto-{sha256(literal.encode('utf-8')).hexdigest()[:8]}",
                canonical=literal,
                aliases=(literal,),
                broader=(),
                work_ids=(),
                review_status="approved",
                origin="auto",
            )
        )
        if len(entries) >= max_entries:
            break
    return entries


def _find_literal(bodies: list[str], key: str, fold: Callable[[str], str] | None) -> str | None:
    """在正文中寻找规范化后等于 key 的字面片段；仅接受等长字符映射以保证逐字命中。"""
    if fold is None:
        return None
    for body in bodies:
        folded = fold(body)
        if len(folded) != len(body):
            continue
        idx = folded.find(key)
        if idx >= 0:
            return body[idx : idx + len(key)]
    return None
