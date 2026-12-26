"""受控词表扩展：纯内核确定性函数，只生成检索候选词（V0.2 方案 B）。

候选词仍须经主题坐标审核状态、逐字校验闸门与逐本授权门控，不绕过任何不变量。
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import Callable, Iterable


@dataclass(frozen=True)
class ControlledEntry:
    entry_id: str
    canonical: str
    aliases: tuple[str, ...]
    broader: tuple[str, ...] = ()
    work_ids: tuple[str, ...] = ()
    review_status: str = "approved"
    origin: str = "manual"


def normalize_term(raw: str, fold: Callable[[str], str] | None = None) -> str:
    """规范化词表键：NFKC、去空白、可选字形折叠、异体字归一、转小写。

    仅用于词表匹配键，不改写正文与展示引文（INV-1）。
    OpenCC s2t 输出「爲」(U+7232)，而库内原文与词表用「為」(U+70BA)。
    """
    text = unicodedata.normalize("NFKC", raw)
    text = "".join(text.split())
    if fold is not None:
        text = fold(text)
    return text.replace("\u7232", "\u70ba").lower()


_QUESTION_SUFFIXES = (
    "是什麼意思", "是什么意思",
    "怎麼理解", "怎么理解",
    "是什麼", "是什么",
    "指什麼", "指什么",
    "的解釋", "的解释",
    "的方法",
    "的意思",
    "何謂", "何谓",
    "何為", "何为",
)


def strip_question_suffix(query: str) -> str:
    """剥离常见中文问法后缀，只做一次，保留原词字面。"""
    for suffix in _QUESTION_SUFFIXES:
        if query.endswith(suffix):
            stem = query[: -len(suffix)].strip()
            if stem:
                return stem
    return query


def expand_query(
    query: str,
    entries: Iterable[ControlledEntry],
    *,
    fold: Callable[[str], str] | None = None,
    limit: int = 12,
) -> list[str]:
    """按精确受控词条扩展检索候选（去重、不含原查询）。

    只接受「规范化查询或其问法主干 == 已审核词条」的精确匹配；
    不做子串推断，避免篡改句被间接救回（AC-07 / INV-1）。
    """
    q = normalize_term(query, fold)
    stem = normalize_term(strip_question_suffix(query), fold)
    if not q:
        return []
    keys = {q, stem}
    candidates: list[str] = []
    seen: set[str] = {q}

    def add(term: str) -> None:
        norm = normalize_term(term, fold)
        if norm and norm not in seen:
            seen.add(norm)
            candidates.append(term)
            if len(candidates) >= limit:
                raise _LimitReached

    try:
        for entry in entries:
            if entry.review_status != "approved":
                continue
            terms = (entry.canonical, *entry.aliases)
            if not any(normalize_term(term, fold) in keys for term in terms if term):
                continue
            for term in (*terms, *entry.broader):
                add(term)
    except _LimitReached:
        pass
    return candidates


class _LimitReached(Exception):
    """内部信号：候选已达上限，提前结束扩展。"""
