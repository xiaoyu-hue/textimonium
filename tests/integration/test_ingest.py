from pathlib import Path

import pytest

from adapters.sqlite.connection import connect, init_db
from adapters.sqlite.corpus_repo import SqliteCorpusRepository
from core.domain.errors import LicenseRecordMissingError
from core.domain.models import ExpressionType, LicenseStatus, Passage
from core.services.ingestion import IngestBatch, LicenseRow, ingest

ROOT = Path(__file__).resolve().parent.parent.parent


def _row(status=LicenseStatus.PUBLIC_DOMAIN):
    return LicenseRow(
        expression_id="e1",
        work_title="测试作品",
        expression_type=ExpressionType.ORIGINAL,
        language="zh",
        translator=None,
        edition="v1",
        license_status=status,
        jurisdiction="test",
        license_evidence="test",
    )


def test_ingest_idempotent(tmp_path):
    db = tmp_path / "t.db"
    conn = connect(db)
    init_db(conn)
    batch = IngestBatch(
        batch_id="b1",
        work_id="w1",
        author="a",
        lcc_class=None,
        licenses={"e1": _row()},
        passages={"e1": [("1.1", "甲"), ("1.2", "乙")]},
    )
    try:
        first = ingest(batch, SqliteCorpusRepository(conn))
        conn.commit()
        second = ingest(batch, SqliteCorpusRepository(conn))
        conn.commit()
        count = conn.execute("SELECT count(*) FROM passages").fetchone()[0]
        assert first["passages"] == 2
        assert second["skipped"] == 1
        assert count == 2
    finally:
        conn.close()


def test_missing_license_raises(tmp_path):
    conn = connect(tmp_path / "t.db")
    init_db(conn)
    batch = IngestBatch(
        batch_id="b2",
        work_id="w1",
        author="a",
        lcc_class=None,
        licenses={},
        passages={"e1": [("1.1", "甲")]},
    )
    try:
        with pytest.raises(LicenseRecordMissingError):
            ingest(batch, SqliteCorpusRepository(conn))
    finally:
        conn.close()


def test_coordinate_offsets_are_codepoints(tmp_path):
    items = [("1.1", "子曰：「學」"), ("1.2", "子曰：「仁」")]
    conn = connect(tmp_path / "t.db")
    init_db(conn)
    batch = IngestBatch(
        batch_id="b3",
        work_id="w1",
        author="a",
        lcc_class=None,
        licenses={"e1": _row()},
        passages={"e1": items},
    )
    try:
        ingest(batch, SqliteCorpusRepository(conn))
        conn.commit()
        repo = SqliteCorpusRepository(conn)
        p1 = repo.get_passage_by_logical("e1", "1.1")
        p2 = repo.get_passage_by_logical("e1", "1.2")
        assert p1 is not None and p2 is not None
        assert p1.body[p1.char_start - p1.char_start :] == "子曰：「學」"
        assert repo.get_full_text("e1")[p2.char_start : p2.char_end] == "子曰：「仁」"
    finally:
        conn.close()
