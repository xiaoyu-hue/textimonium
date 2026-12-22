"""主题坐标索引端口。实现位于 adapters/topics/file_index.py。"""

from __future__ import annotations

from typing import Protocol

from core.domain.models import TopicCoordinate


class TopicIndex(Protocol):
    def lookup(self, query: str) -> list[TopicCoordinate]: ...

    def all_approved(self) -> list[TopicCoordinate]: ...
