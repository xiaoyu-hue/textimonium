"""MCP 证据上下文与序列化：只依赖内核端口与 SQLite 适配器。"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from adapters.sqlite.connection import connect, init_db
from adapters.sqlite.corpus_repo import SqliteCorpusRepository
from adapters.sqlite.retriever import SqliteRetriever
from adapters.text.opencc_normalizer import OpenccNormalizer
from adapters.topics.file_index import SqliteTopicIndex
from adapters.vocabularies.file_vocabulary import FileVocabulary
from core.domain.models import EvidenceHit, QueryResult, RefusalResult
from core.ports.corpus import CorpusRepository


@dataclass
class EvidenceContext:
    db_path: str
    conn: sqlite3.Connection
    corpus: CorpusRepository
    retriever: SqliteRetriever
    topics: SqliteTopicIndex
    normalizer: OpenccNormalizer
    vocabulary: FileVocabulary
    router: object | None = None


_SHARED_VOCABULARY = FileVocabulary.load_default()


def _load_optional_router():
    try:
        from apps.router import load_optional_router
    except ImportError:
        return None
    return load_optional_router()


def open_context(db_path: str | Path) -> EvidenceContext:
    conn = connect(db_path)
    init_db(conn)
    return EvidenceContext(
        db_path=str(db_path),
        conn=conn,
        corpus=SqliteCorpusRepository(conn),
        retriever=SqliteRetriever(conn),
        topics=SqliteTopicIndex(conn),
        normalizer=OpenccNormalizer(),
        vocabulary=_SHARED_VOCABULARY,
        router=_load_optional_router(),
    )


def serialize_hit(hit: EvidenceHit, nested: bool = False) -> dict[str, Any]:
    data: dict[str, Any] = {
        "urn": str(hit.urn),
        "logical_passage": hit.urn.logical_passage,
        "expression_id": hit.expression_id,
        "expression_type": hit.expression_type.value,
        "language": hit.language,
        "license_status": hit.license_status.value,
        "work_title": hit.work_title,
        "translator": hit.translator,
        "license_evidence": hit.license_evidence,
        "quote": hit.quote,
        "char_start": hit.char_start,
        "char_end": hit.char_end,
        "verification": hit.verification.value,
    }
    if not nested:
        data["counterparts"] = [serialize_hit(c, True) for c in hit.counterparts]
    return data


def serialize_result(result: QueryResult | RefusalResult) -> dict[str, Any]:
    if isinstance(result, RefusalResult):
        return {
            "status": "refusal",
            "reason": result.reason.value,
            "message": result.message,
            "gap_recorded": result.gap_recorded,
        }
    return {
        "status": result.status,
        "degraded": result.degraded,
        "groups": [
            {"route": name, "hits": [serialize_hit(h) for h in hits]}
            for name, hits in result.groups
        ],
        "conflict_note": result.conflict_note,
    }
