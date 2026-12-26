"""章节层级工具：按 CTS 逻辑坐标的点分层级限定上下文边界。

纯函数模块，零依赖：`1.2.3` 的父章节为 `1.2`，`1.2` 的父章节为 `1`，
单级坐标（如《道德經》的 `1`）无父章节，上下文退化为表达内顺序窗口。
不新增主题坐标，不改变逐字校验与授权门控。
"""

from __future__ import annotations

from collections.abc import Sequence


def parent_scope(logical: str) -> str | None:
    """返回逻辑坐标的父章节路径；单级坐标返回 None。"""
    parts = logical.split(".")
    return ".".join(parts[:-1]) if len(parts) > 1 else None


def sibling_window(
    logicals: Sequence[str], target: str, radius: int = 1
) -> list[str]:
    """在以 target 为中心的连续邻域内，仅保留与 target 同一父章节的兄弟坐标。

    先按存储顺序切片再按父章节过滤，不用更远的跨章段落补位，
    因此展开阅读不会把上一章末段或下一章首段混入本章上下文。
    """
    if radius < 0 or target not in logicals:
        return []
    scope = parent_scope(target)
    idx = logicals.index(target)
    lo = max(0, idx - radius)
    hi = min(len(logicals), idx + radius + 1)
    return [
        cand
        for cand in logicals[lo:hi]
        if scope is None or parent_scope(cand) == scope
    ]
