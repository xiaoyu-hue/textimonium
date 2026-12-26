"""零模型确定性路由器：只做字面共现候选，供无需外部模型时启用。"""

from __future__ import annotations

from apps.router.contract import guarded_hits
from core.domain.models import EvidenceHit
from core.domain.urn import build_urn
from core.ports.corpus import CorpusRepository
from core.services.vocabulary import strip_question_suffix


def _bigrams(text: str) -> set[str]:
    return {text[i : i + 2] for i in range(len(text) - 1)}


class DeterministicRouter:
    def suggest_urns(self, question: str) -> list[str]:
        return []

    def suggest_evidence_hits(
        self, question: str, corpus: CorpusRepository
    ) -> list[EvidenceHit]:
        stem = strip_question_suffix(question.strip())
        grams = _bigrams(stem) if len(stem) >= 2 else set()
        short = len(grams) == 0 and len(stem) >= 1
        if not grams and not short:
            return []
        scored: list[tuple[int, str]] = []
        for expr in corpus.list_expressions():
            work_urn = corpus.get_work_urn(expr.work_id)
            for logical in corpus.list_logical_passages(expr.expression_id):
                passage = corpus.get_passage_by_logical(expr.expression_id, logical)
                if passage is None:
                    continue
                score = passage.body.count(stem) if short else len(grams & _bigrams(passage.body))
                if score >= 1:
                    urn = str(
                        build_urn(
                            work_urn.namespace,
                            work_urn.textgroup,
                            work_urn.work,
                            expr.expression_id,
                            logical,
                        )
                    )
                    scored.append((score, urn))
        scored.sort(key=lambda item: (-item[0], item[1]))
        return guarded_hits([urn for _, urn in scored[:10]], corpus)
