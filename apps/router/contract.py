"""可选本地路由契约：只输出坐标，不生成文字。"""

from __future__ import annotations

from typing import Protocol

from core.domain.models import EvidenceHit
from core.ports.corpus import CorpusRepository
from core.services.passage import hit_from_passage


class LocalModelRouter(Protocol):
    def suggest_urns(self, question: str) -> list[str]:
        """返回候选 CTS URN 字符串；不得返回解释性文字。"""
        ...

    def suggest_evidence_hits(
        self, question: str, corpus: CorpusRepository
    ) -> list[EvidenceHit]:
        """把候选 URN 经逐字校验与授权门控回读为证据对象。"""
        ...


def guarded_hits(urns: list[str], corpus: CorpusRepository, max_hits: int = 5) -> list[EvidenceHit]:
    """统一闸门：任何模型输出的 URN 都必须通过 hit_from_passage 才能成为证据。"""
    hits: list[EvidenceHit] = []
    seen: set[str] = set()
    for urn in urns:
        if not urn.startswith("urn:cts:") or urn in seen:
            continue
        seen.add(urn)
        try:
            hits.append(hit_from_passage(corpus, urn))
        except Exception:
            continue
        if len(hits) >= max_hits:
            break
    return hits
