"""NFR-13 静态调用图检查：所有 EvidenceHit 构造路径必须过逐字校验闸门。"""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOTS = (ROOT / "core", ROOT / "apps" / "api", ROOT / "apps" / "mcp", ROOT / "apps" / "router")


def _has_verify_call(node: ast.AST) -> bool:
    return any(
        isinstance(child, ast.Call)
        and isinstance(child.func, ast.Name)
        and child.func.id == "verify"
        for child in ast.walk(node)
    )


def test_every_evidence_hit_constructor_is_guarded_by_verify():
    checked = 0
    for source_root in SOURCE_ROOTS:
        for path in sorted(source_root.rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for func in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
                hits = [
                    n
                    for n in ast.walk(func)
                    if isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Name)
                    and n.func.id == "EvidenceHit"
                ]
                if not hits:
                    continue
                checked += len(hits)
                assert _has_verify_call(func), f"{path}:{func.lineno} {func.name} 构造 EvidenceHit 但未调用 verify()"
    assert checked >= 4, "静态检查未覆盖预期的证据构造路径"


def test_evidence_hit_domain_rejects_unverified_text():
    import pytest

    from core.domain.errors import DomainInvariantError
    from core.domain.models import EvidenceHit, ExpressionType, LicenseStatus, Verification
    from core.domain.urn import build_urn

    urn = build_urn("textimonium", "analects", "confucian_analects", "analects-zh-original", "1.1", 0, 5)
    with pytest.raises(DomainInvariantError):
        EvidenceHit(
            urn=urn,
            expression_id="analects-zh-original",
            expression_type=ExpressionType.ORIGINAL,
            language="zh-Hant",
            license_status=LicenseStatus.PUBLIC_DOMAIN,
            quote="學而時習之",
            char_start=0,
            char_end=5,
            verification=Verification.NOT_FOUND,
        )
