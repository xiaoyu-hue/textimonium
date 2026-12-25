"""V0.2 方案 B 受控词表端到端契约测试（本机 API 与 MCP）。"""

from __future__ import annotations

import io
import json
from pathlib import Path

from fastapi.testclient import TestClient

from adapters.sqlite.connection import connect
from apps.api.main import create_app
from apps.mcp.server import serve
from scripts.ingest import main as run_ingest


def _db(tmp_path: Path) -> Path:
    db = tmp_path / "t.db"
    run_ingest(["--db", str(db)])
    return db


def test_vocabulary_question_variants_hit_approved_coordinates(tmp_path):
    client = TestClient(create_app(_db(tmp_path)))
    for question in ("仁爱是什么", "无为而治的意思", "学习的方法"):
        body = client.post("/api/query", json={"query": question}).json()
        assert body["status"] == "ok", question
        hits = [h for g in body["groups"] for h in g["hits"]]
        assert hits and all(h["verification"] == "VERBATIM_OK" for h in hits)
        assert any(g["route"] == "concept" for g in body["groups"])


def test_vocabulary_preserves_refusal_and_degraded_contracts(tmp_path):
    db = _db(tmp_path)
    client = TestClient(create_app(db))
    for question in ("學而時習知", "量子纠缠实验验证"):
        body = client.post("/api/query", json={"query": question}).json()
        assert body["status"] == "refusal"
        assert body["reason"] == "NO_VERBATIM_EVIDENCE"
    degraded = client.post("/api/query", json={"query": "學"}).json()
    assert degraded["status"] == "ok" and degraded["degraded"] is True
    assert all(h["quote"] == "學" for h in degraded["groups"][0]["hits"])
    conn = connect(db)
    try:
        assert conn.execute("SELECT count(*) FROM gap_records").fetchone()[0] >= 2
    finally:
        conn.close()


def test_mcp_query_uses_same_controlled_vocabulary(tmp_path):
    db = _db(tmp_path)
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                    "clientInfo": {"name": "t", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "query", "arguments": {"question": "仁爱是什么"}}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "query", "arguments": {"question": "學而時習知"}}},
    ]
    stdout = io.StringIO()
    serve(db, io.StringIO("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in messages)), stdout)
    frames = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    by_id = {f["id"]: f for f in frames if "id" in f}
    assert '"status": "ok"' in by_id[2]["result"]["content"][0]["text"]
    assert '"route": "concept"' in by_id[2]["result"]["content"][0]["text"]
    assert "库中无原文可引" in by_id[3]["result"]["content"][0]["text"]
