"""多作品隔离与查询侧繁简归一化集成测试（合成语料，不涉及真实版权文本）。"""

from fastapi.testclient import TestClient

from adapters.sqlite.connection import connect, init_db
from adapters.sqlite.corpus_repo import SqliteCorpusRepository
from adapters.sqlite.retriever import SqliteRetriever
from adapters.text.opencc_normalizer import OpenccNormalizer
from adapters.topics.file_index import SqliteTopicIndex
from apps.api.main import create_app
from core.domain.models import ExpressionType, LicenseStatus, WorkUrn
from core.services.ingestion import IngestBatch, LicenseRow, ingest
from core.services.presenter import present
from core.services.query_router import plan_query


def _row(expression_id: str, work_title: str) -> LicenseRow:
    return LicenseRow(
        expression_id=expression_id,
        work_title=work_title,
        expression_type=ExpressionType.ORIGINAL,
        language="zh-Hant",
        translator=None,
        edition="synthetic-v1",
        license_status=LicenseStatus.PUBLIC_DOMAIN,
        jurisdiction="test",
        license_evidence="synthetic fixture",
    )


def _seed(db):
    conn = connect(db)
    init_db(conn)
    for batch in (
        IngestBatch(
            batch_id="fixture-a",
            work_id="book_a",
            author="fixture",
            lcc_class=None,
            licenses={"a-zh": _row("a-zh", "合成书甲")},
            passages={"a-zh": [("1.1", "學而時習之"), ("1.2", "仁者愛人")]},
            work_urn=WorkUrn("textimonium", "group_a", "work_a"),
        ),
        IngestBatch(
            batch_id="fixture-b",
            work_id="book_b",
            author="fixture",
            lcc_class=None,
            licenses={"b-zh": _row("b-zh", "合成书乙")},
            passages={"b-zh": [("1.1", "道可道非常道"), ("1.2", "上善若水")]},
            work_urn=WorkUrn("textimonium", "group_b", "work_b"),
        ),
    ):
        ingest(batch, SqliteCorpusRepository(conn))
        conn.commit()
    return conn


def _query(conn, text: str):
    corpus = SqliteCorpusRepository(conn)
    plan = plan_query(
        text,
        SqliteTopicIndex(conn),
        SqliteRetriever(conn),
        corpus,
        normalizer=OpenccNormalizer(),
    )
    return present(plan, corpus)


def test_two_books_get_distinct_urn_prefixes(tmp_path):
    conn = _seed(tmp_path / "t.db")
    try:
        a = _query(conn, "學而時習之")
        b = _query(conn, "道可道非常道")
        assert a.status == "ok" and b.status == "ok"
        urn_a = str(a.groups[0][1][0].urn)
        urn_b = str(b.groups[0][1][0].urn)
        assert urn_a.startswith("urn:cts:textimonium:group_a.work_a.a-zh:1.1")
        assert urn_b.startswith("urn:cts:textimonium:group_b.work_b.b-zh:1.1")
    finally:
        conn.close()


def test_counterparts_do_not_leak_across_books(tmp_path):
    conn = _seed(tmp_path / "t.db")
    try:
        repo = SqliteCorpusRepository(conn)
        mates = repo.get_counterparts("1.1", "a-zh", "book_a")
        assert [p.expression_id for p in mates] == []
        assert repo.get_counterparts("1.1", "a-zh")  # 不传 work_id 时仍为旧行为
    finally:
        conn.close()


def test_simplified_query_hits_traditional_verbatim(tmp_path):
    conn = _seed(tmp_path / "t.db")
    try:
        result = _query(conn, "学而时习之")
        assert result.status == "ok"
        hit = result.groups[0][1][0]
        assert hit.quote == "學而時習之"
        assert hit.verification.value == "VERBATIM_OK"
        assert _query(conn, "学而时习知").message == "库中无原文可引"
    finally:
        conn.close()


def test_out_of_range_char_offset_rejected(tmp_path):
    db = tmp_path / "t.db"
    conn = _seed(db)
    conn.close()
    client = TestClient(create_app(db))
    resp = client.get(
        "/api/passages/urn:cts:textimonium:group_a.work_a.a-zh:1.1@999-1003"
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == "E-002"
