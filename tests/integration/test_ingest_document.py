"""FR-012 单文档导入与授权门控集成测试。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from adapters.sqlite.connection import connect
from scripts.ingest import load_licenses

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "ingest_document.py"
TEI = """<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>
<div n="1"><p n="1">  道可道，  非常道。  </p></div>
</body></text></TEI>
"""


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )


def test_tei_ingest_is_idempotent_and_records_cleanup_audit(tmp_path):
    db = tmp_path / "doc.db"
    tei = tmp_path / "book.xml"
    tei.write_text(TEI, encoding="utf-8")
    licenses = load_licenses(ROOT / "corpora" / "LICENSES.csv")
    assert "analects-zh-original" in licenses

    cmd = (
        "--tei", str(tei),
        "--expression-id", "analects-zh-original",
        "--work-id", "tei_sample",
        "--db", str(db),
        "--batch-id", "tei-sample-v1",
    )
    first = _run(*cmd)
    assert first.returncode == 0, first.stderr
    assert "导入完成" in first.stdout
    conn = connect(db)
    try:
        assert conn.execute("SELECT count(*) FROM passages").fetchone()[0] == 1
        assert conn.execute("SELECT body FROM passages").fetchone()[0] == "道可道， 非常道。"
        audit = conn.execute(
            "SELECT detail FROM ingest_audits WHERE action='cleanup' AND batch_id='tei-sample-v1'"
        ).fetchone()
        assert audit is not None and "清洗 1 处" in audit[0]
    finally:
        conn.close()

    second = _run(*cmd)
    assert second.returncode == 0, second.stderr
    conn = connect(db)
    try:
        assert conn.execute("SELECT count(*) FROM passages").fetchone()[0] == 1
    finally:
        conn.close()


def test_ingest_rejects_unlicensed_expression_without_writing(tmp_path):
    db = tmp_path / "doc.db"
    tei = tmp_path / "book.xml"
    tei.write_text(TEI, encoding="utf-8")
    result = _run("--tei", str(tei), "--expression-id", "unlicensed-expression", "--db", str(db))
    assert result.returncode != 0
    assert "授权台账缺少" in result.stderr
    if db.exists():
        conn = connect(db)
        try:
            tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            assert "passages" not in tables or conn.execute("SELECT count(*) FROM passages").fetchone()[0] == 0
        finally:
            conn.close()


def test_zim_entry_ingest(tmp_path):
    db = tmp_path / "doc.db"
    entry = tmp_path / "entry.txt"
    entry.write_text("第一章原文\n\n第二章原文\n", encoding="utf-8")
    result = _run(
        "--zim-entry", str(entry),
        "--expression-id", "analects-zh-original",
        "--work-id", "zim_sample",
        "--db", str(db),
    )
    assert result.returncode == 0, result.stderr
    conn = connect(db)
    try:
        rows = conn.execute("SELECT logical_passage, body FROM passages ORDER BY logical_passage").fetchall()
        assert [tuple(r) for r in rows] == [("1", "第一章原文"), ("2", "第二章原文")]
    finally:
        conn.close()
