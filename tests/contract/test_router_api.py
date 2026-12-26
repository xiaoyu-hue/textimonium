"""V0.3 可选本地模型路由契约测试：坐标闸门与默认关闭。"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from fastapi.testclient import TestClient

from adapters.sqlite.connection import connect
from apps.api.main import create_app
from apps.router.local_http import LocalHttpRouter
from scripts.ingest import main as run_ingest


def _db(tmp_path: Path) -> Path:
    db = tmp_path / "t.db"
    run_ingest(["--db", str(db)])
    return db


def test_router_disabled_by_default(tmp_path, monkeypatch):
    monkeypatch.delenv("TEXTIMONIUM_ROUTER", raising=False)
    client = TestClient(create_app(_db(tmp_path)))
    body = client.post("/api/query", json={"query": "仁是什么"}).json()
    assert "router" not in {g["route"] for g in body["groups"]}


def test_deterministic_router_output_passes_verbatim_gate(tmp_path, monkeypatch):
    monkeypatch.setenv("TEXTIMONIUM_ROUTER", "deterministic")
    client = TestClient(create_app(_db(tmp_path)))
    body = client.post("/api/query", json={"query": "仁是什么"}).json()
    groups = {g["route"]: g["hits"] for g in body["groups"]}
    assert "router" in groups
    assert all(h["verification"] == "VERBATIM_OK" for h in groups["router"])
    assert all(h["urn"].startswith("urn:cts:") for h in groups["router"])


def test_local_http_router_keeps_only_verified_urns_and_no_generated_text(tmp_path):
    db = _db(tmp_path)
    conn = connect(db)
    try:
        valid = conn.execute(
            "SELECT expression_id, logical_passage FROM passages WHERE expression_id='analects-zh-original' AND logical_passage='1.1'"
        ).fetchone()
        urn = f"urn:cts:textimonium:analects.confucian_analects.{valid['expression_id']}:{valid['logical_passage']}"

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                payload = json.dumps({"urns": ["not-a-urn", "柏拉图认为正义是……", urn]}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args):
                return

        server = HTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            router = LocalHttpRouter(f"http://127.0.0.1:{server.server_port}/suggest")
            from adapters.sqlite.corpus_repo import SqliteCorpusRepository

            hits = router.suggest_evidence_hits("任意问题", SqliteCorpusRepository(conn))
            assert len(hits) == 1
            assert str(hits[0].urn).startswith(urn)
            assert hits[0].verification.value == "VERBATIM_OK"
            assert "柏拉图" not in hits[0].quote
        finally:
            server.shutdown()
            server.server_close()
    finally:
        conn.close()
