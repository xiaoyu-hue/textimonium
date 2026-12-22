"""逐字校验闸门（INV-1）。

独立于检索引擎的确定性纯函数。基于入库原文的原始 Unicode 码点序列，
不做 NFKC、简繁、全角半角或标点归一化。
"""

from __future__ import annotations

from dataclasses import dataclass

from core.domain.models import Verification


@dataclass(frozen=True)
class Verdict:
    status: Verification
    abs_start: int = -1
    abs_end: int = -1


def verify(body: str, quote: str, char_start: int) -> Verdict:
    """在段落正文中精确查找引文，返回绝对码点偏移。"""
    if not quote or not body or len(quote) > len(body):
        return Verdict(Verification.NOT_FOUND)
    pos = body.find(quote)
    if pos < 0:
        return Verdict(Verification.NOT_FOUND)
    start = char_start + pos
    return Verdict(Verification.VERBATIM_OK, start, start + len(quote))
