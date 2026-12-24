"""查询侧文字变体生成端口；实现位于 adapters/text/。"""

from __future__ import annotations

from typing import Protocol


class QueryNormalizer(Protocol):
    def to_traditional(self, text: str) -> str: ...


class IdentityNormalizer:
    """默认恒等实现，供未装配适配器的调用方使用。"""

    def to_traditional(self, text: str) -> str:
        return text
