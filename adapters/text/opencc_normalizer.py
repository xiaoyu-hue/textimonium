"""基于 OpenCC 的查询侧简体转繁体适配器。

只生成检索候选，不改写库中正文与展示引文。OpenCC 为一对多映射，
候选能否作为引文展示仍由 core/services/verbatim.py 的逐字闸门裁定（INV-1）。
"""

from __future__ import annotations

from functools import lru_cache


@lru_cache(maxsize=1)
def _converter():
    from opencc import OpenCC

    return OpenCC("s2t")


class OpenccNormalizer:
    def to_traditional(self, text: str) -> str:
        return _converter().convert(text)
