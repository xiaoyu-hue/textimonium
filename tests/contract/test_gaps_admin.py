"""FR-013 缺口回看本机接口与维护命令行契约测试。"""

from __future__ import annotations

import csv
import io
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from adapters.sqlite.connection import connect
from apps.api.main import create_app
from scripts.ingest import main as run_ingest

ROOT = Path(__file__).resolve().parents[2]


def _db(tmp_path: Path) -> Path:
    db = tmp_path / "t.db"
    run_ingest(["--db", str(db)])
    return db


def _record_gaps(db: Path) -> None:
    conn = connect(db)
    try:
        for q, route, reason, at in [
            ("量子纠缠实验验证", "concept", "NO_VERBATIM_EVIDENCE", "2026-12-24 10:00:00"),
            ("量子 纠缠实验验证", "concept", "NO_VERBATIM_EVIDENCE", "2026-12-24 11:00:00"),
            ("量子糾纏實驗驗證", "fragment", "DEGRADED_NO_HIT", "2026-12-24 12:00:00"),
            ("非库内命题", "concept", "NO_VERBATIM_EVIDENCE", "2026-12-24 13:00:00"),
        ]:
            conn.execute(
                "INSERT INTO gap_records(raw_query, route, reason, created_at) VALUES (?,?,?,?)",
                (q, route, reason, at),
            )
        conn.commit()
    finally:
        conn.close()


def test_gap_summary_aggregates_sorts_and_exposes_todo_and_audits(tmp_path):
    db = _db(tmp_path)
    _record_gaps(db)
    client = TestClient(create_app(db))
    body = client.get("/api/gaps/summary").json()
    assert body["total_records"] == 4
    assert body["items"][0]["normalized_query"] == "量子糾纏實驗驗證"
    assert body["items"][0]["count"] == 3
    assert body["items"][0]["routes"] == ["concept", "fragment"]
    assert body["items"][0]["suggestion"].startswith("库外缺口")
    assert {row["normalized_query"] for row in body["todo"]} == {"量子糾纏實驗驗證", "非庫內命題"}
    assert body["audits"] and all("batch_id" in a for a in body["audits"])

    filtered = client.get("/api/gaps/summary?min_count=2").json()
    assert [i["normalized_query"] for i in filtered["items"]] == ["量子糾纏實驗驗證"]
    recent = client.get("/api/gaps/summary?sort=recent").json()
    assert recent["items"][0]["normalized_query"] == "非庫內命題"


def test_gap_csv_export_is_parseable_and_min_count_filtered(tmp_path):
    db = _db(tmp_path)
    _record_gaps(db)
    client = TestClient(create_app(db))
    response = client.get("/api/gaps/export.csv?min_count=2")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "attachment" in response.headers["content-disposition"]
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert len(rows) == 1
    assert rows[0]["normalized_query"] == "量子糾纏實驗驗證"
    assert rows[0]["count"] == "3"


def test_public_demo_hides_gap_summary_and_csv(tmp_path):
    db = _db(tmp_path)
    client = TestClient(create_app(db, public_demo=True))
    assert client.get("/api/gaps/summary").status_code == 404
    assert client.get("/api/gaps/export.csv").status_code == 404


def test_maintainer_cli_exports_csv(tmp_path):
    db = _db(tmp_path)
    _record_gaps(db)
    out = tmp_path / "gaps.csv"
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "gaps.py"), "--db", str(db), "--csv", "--output", str(out)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "已导出" in proc.stdout
    rows = list(csv.DictReader(out.read_text(encoding="utf-8").splitlines()))
    assert len(rows) == 2
    assert rows[0]["count"] == "3"
