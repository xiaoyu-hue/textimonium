"""展示授权门控服务（INV-4）。"""

from __future__ import annotations

from dataclasses import dataclass

from core.domain.license import DISPLAY_EXCERPT, DISPLAY_FULL, allowed
from core.domain.models import Expression


@dataclass(frozen=True)
class DisplayPolicy:
    full: bool
    excerpt_chars: int
    notice: str | None


def resolve_display(expression: Expression, max_excerpt_chars: int = 80) -> DisplayPolicy:
    """按逐本授权状态决定展示范围，不因运行环境放宽。"""
    if allowed(expression.license_status, DISPLAY_FULL):
        return DisplayPolicy(full=True, excerpt_chars=0, notice=None)
    if allowed(expression.license_status, DISPLAY_EXCERPT):
        return DisplayPolicy(
            full=False,
            excerpt_chars=max_excerpt_chars,
            notice="该版本受版权限制，仅提供坐标",
        )
    return DisplayPolicy(full=False, excerpt_chars=0, notice="该版本未核验授权，不提供正文")
