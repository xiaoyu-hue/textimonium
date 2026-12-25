"""语料仓储端口。实现位于 adapters/sqlite/corpus_repo.py。"""

from __future__ import annotations

from typing import Protocol

from core.domain.models import Expression, Passage, WorkUrn


class CorpusRepository(Protocol):
    def get_expression(self, expression_id: str) -> Expression | None: ...

    def get_work_title(self, work_id: str) -> str: ...

    def get_work_urn(self, work_id: str) -> WorkUrn: ...

    def list_expressions(self) -> list[Expression]: ...

    def get_full_text(self, expression_id: str) -> str: ...

    def set_full_text(self, expression_id: str, full_text: str) -> None: ...

    def get_passage_by_logical(
        self, expression_id: str, logical_passage: str
    ) -> Passage | None: ...

    def get_passages_by_logical(
        self, expression_ids: list[str], logical_passages: list[str]
    ) -> list[Passage]: ...

    def get_context(
        self, expression_id: str, logical_passage: str, radius: int = 1
    ) -> list[Passage]: ...

    def list_logical_passages(self, expression_id: str) -> list[str]: ...

    def get_counterparts(
        self,
        logical_passage: str,
        exclude_expression_id: str,
        work_id: str | None = None,
    ) -> list[Passage]: ...

    def upsert_work(
        self,
        work_id: str,
        title: str,
        author: str,
        lcc_class: str | None,
        urn: WorkUrn | None = None,
    ) -> None: ...

    def upsert_expression(self, expression: Expression) -> None: ...

    def replace_passages(self, expression_id: str, passages: list[Passage]) -> None: ...

    def upsert_alignment(
        self,
        logical_passage: str,
        source_expression_id: str,
        target_expression_id: str,
        confidence: float,
        reviewed_by: str | None,
    ) -> None: ...

    def add_audit(self, batch_id: str, step: str, input_hash: str, action: str, detail: str) -> None: ...

    def has_batch(self, batch_id: str, input_hash: str) -> bool: ...

    def record_gap(self, raw_query: str, route: str, reason: str) -> None: ...

    def list_gaps(self, limit: int = 100) -> list[dict[str, object]]: ...

    def list_all_gaps(self, limit: int = 10000) -> list[dict[str, object]]: ...

    def list_ingest_audits(self, limit: int = 200) -> list[dict[str, object]]: ...

    def list_topic_aliases(self) -> list[str]: ...

    def get_schema_version(self) -> int: ...

    def set_schema_version(self, version: int) -> None: ...
