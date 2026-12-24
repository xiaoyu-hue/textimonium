"""六步语料导入编排。"""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256

from core.domain.errors import CoordinateConflictError, LicenseDeniedError, LicenseRecordMissingError
from core.domain.license import INGEST, assert_allowed
from core.domain.models import Expression, ExpressionType, LicenseStatus, Passage, WorkUrn
from core.ports.corpus import CorpusRepository


@dataclass(frozen=True)
class LicenseRow:
    expression_id: str
    work_title: str
    expression_type: ExpressionType
    language: str
    translator: str | None
    edition: str
    license_status: LicenseStatus
    jurisdiction: str
    license_evidence: str
    source_url: str | None = None
    checked_at: str = ""
    checked_by: str = ""


@dataclass(frozen=True)
class IngestBatch:
    batch_id: str
    work_id: str
    author: str
    lcc_class: str | None
    licenses: dict[str, LicenseRow]
    passages: dict[str, list[tuple[str, str]]]
    alignments: list[tuple[str, str, str]] = field(default_factory=list)
    input_hash: str = ""
    work_urn: WorkUrn | None = None

    def compute_hash(self) -> str:
        payload = "".join(
            f"{expr}|{logical}|{body}"
            for expr, items in sorted(self.passages.items())
            for logical, body in items
        )
        return sha256(payload.encode("utf-8")).hexdigest()


def _build_passages(
    expression_id: str, items: list[tuple[str, str]]
) -> tuple[str, list[Passage]]:
    """按坐标顺序拼接全文并计算 Unicode 码点偏移。"""
    parts: list[str] = []
    passages: list[Passage] = []
    seen_logical: set[str] = set()
    cursor = 0
    for logical, body in items:
        if logical in seen_logical:
            raise CoordinateConflictError(f"{expression_id}:{logical}")
        seen_logical.add(logical)
        start = cursor
        end = start + len(body)
        passages.append(Passage(None, expression_id, logical, body, start, end))
        parts.append(body)
        cursor = end + 1
    return "\n".join(parts), passages


def ingest(batch: IngestBatch, corpus: CorpusRepository) -> dict[str, int]:
    """执行六步导入，返回统计信息。任一步异常由调用方整批回滚。"""
    digest = batch.input_hash or batch.compute_hash()
    for step in ("登记核验", "解析", "清洗留痕", "切段坐标", "版本对齐", "入库建索引"):
        corpus.add_audit(batch.batch_id, step, digest, "start", "")

    # 步骤 1：授权核验
    for expression_id in batch.passages:
        row = batch.licenses.get(expression_id)
        if row is None:
            raise LicenseRecordMissingError(expression_id)
        assert_allowed(row.license_status, INGEST)

    if corpus.has_batch(batch.batch_id, digest):
        return {"skipped": 1, "passages": 0, "expressions": 0}

    corpus.upsert_work(
        batch.work_id,
        next(iter(batch.licenses.values())).work_title,
        batch.author,
        batch.lcc_class,
        batch.work_urn,
    )

    counts = {"skipped": 0, "passages": 0, "expressions": 0}
    for expression_id, items in batch.passages.items():
        row = batch.licenses[expression_id]
        full_text, passages = _build_passages(expression_id, items)
        expression = Expression(
            expression_id=expression_id,
            work_id=batch.work_id,
            language=row.language,
            expression_type=row.expression_type,
            edition_note=row.edition,
            license_status=row.license_status,
            license_evidence=row.license_evidence,
            translator=row.translator,
            source_url=row.source_url,
        )
        corpus.upsert_expression(expression)
        corpus.set_full_text(expression_id, full_text)
        corpus.replace_passages(expression_id, passages)
        counts["expressions"] += 1
        counts["passages"] += len(passages)

    for logical, source_id, target_id in batch.alignments:
        corpus.upsert_alignment(logical, source_id, target_id, 1.0, "manual-structure")

    for step in ("登记核验", "解析", "清洗留痕", "切段坐标", "版本对齐", "入库建索引"):
        corpus.add_audit(batch.batch_id, step, digest, "done", "")
    return counts
