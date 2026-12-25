"""受控词表端口（V0.2 方案 B）；实现位于 adapters/vocabularies/。"""

from __future__ import annotations

from typing import Protocol


class Vocabulary(Protocol):
    def expand(self, query: str) -> list[str]:
        """返回人工审核的受控检索候选词，不生成引文与答案。"""
        ...
