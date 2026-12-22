"""检索端口。实现位于 adapters/sqlite/retriever.py。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class FragmentCandidate:
    passage_id: int
    expression_id: str
    logical_passage: str
    body: str
    char_start: int
    degraded: bool = False


class Retriever(Protocol):
    def search_fragment(
        self, query: str, expression_ids: list[str], limit: int = 20
    ) -> list[FragmentCandidate]: ...
