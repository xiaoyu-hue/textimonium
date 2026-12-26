"""V0.3 可选「问题→坐标」路由适配器（方案 C），可整目录删除（A-8）。

本目录不是内核的一部分：只向装配层提供已过逐字校验与授权门控的 EvidenceHit，
不生成解释文字、不发起外部网络请求。
"""

from __future__ import annotations

import os

from apps.router.contract import LocalModelRouter
from apps.router.deterministic import DeterministicRouter
from apps.router.local_http import LocalHttpRouter


def load_optional_router() -> LocalModelRouter | None:
    """按环境变量显式启用；默认关闭，不加载任何模型。"""
    mode = os.environ.get("TEXTIMONIUM_ROUTER", "").strip().lower()
    if mode == "local-http":
        url = os.environ.get("TEXTIMONIUM_ROUTER_URL", "")
        return LocalHttpRouter(url) if url else None
    if mode == "deterministic":
        return DeterministicRouter()
    return None


__all__ = ["LocalModelRouter", "LocalHttpRouter", "DeterministicRouter", "load_optional_router"]
