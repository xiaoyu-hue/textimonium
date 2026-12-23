from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from adapters.sqlite.connection import connect
from apps.api.main import create_app
from scripts.ingest import main as run_ingest

ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.fixture
def client(tmp_path):
    db = tmp_path / "t.db"
    run_ingest(["--db", str(db)])
    return TestClient(create_app(db))


def test_ac01_concept(client):
    r = client.post("/api/query", json={"query": "仁是什么"}).json()
    assert r["status"] == "ok"
    hits = [h for g in r["groups"] for h in g["hits"]]
    assert len(hits) >= 3
    assert all(h["verification"] == "VERBATIM_OK" for h in hits)
    assert all(h["counterparts"] for h in hits)


def test_ac02_fragment(client):
    r = client.post("/api/query", json={"query": "學而時習之"}).json()
    assert r["status"] == "ok"
    hit = [h for g in r["groups"] for h in g["hits"]][0]
    assert "學而時習之" in hit["quote"]
    assert hit["logical_passage"] == "1.1"


def test_ac03_degraded(client):
    r = client.post("/api/query", json={"query": "學"}).json()
    assert r["status"] == "ok"
    assert r["degraded"] is True
    assert all(h["quote"] == "學" for h in r["groups"][0]["hits"])


def test_ac04_stance_conflict(client):
    r = client.post("/api/query", json={"query": "人性可改变吗"}).json()
    assert r["status"] == "ok"
    assert r["conflict_note"] == "说法冲突"
    routes = {g["route"] for g in r["groups"]}
    assert {"support", "oppose"} <= routes


def test_ac05_refusal_and_gap(client):
    before = len(client.get("/api/gaps").json()["items"])
    r = client.post("/api/query", json={"query": "量子纠缠实验验证"}).json()
    assert r["status"] == "refusal"
    assert r["message"] == "库中无原文可引"
    assert r["gap_recorded"] is True
    assert len(client.get("/api/gaps").json()["items"]) == before + 1


def test_ac06_restricted_license(client):
    conn = connect(client.app.state.db_path)
    try:
        conn.execute(
            "UPDATE expressions SET license_status='restricted' WHERE expression_id='analects-en-legge'"
        )
        conn.commit()
        r = client.post("/api/query", json={"query": "By nature"}).json()
        assert r["status"] == "ok"
        hit = [h for g in r["groups"] for h in g["hits"]][0]
        assert hit["license_status"] == "restricted"
        assert len(hit["quote"]) <= 80
        assert hit["quote"] in hit["quote"]
    finally:
        conn.close()


def test_ac07_near_miss_rejected(client):
    r = client.post("/api/query", json={"query": "學而時習知"}).json()
    assert r["status"] == "refusal"
    assert r["reason"] == "NO_VERBATIM_EVIDENCE"


def test_ac09_import_idempotent(client):
    before = client.get("/api/health").json()["passages"]
    run_ingest(["--db", str(client.app.state.db_path)])
    after = client.get("/api/health").json()["passages"]
    assert before == after


def test_context_and_passage_endpoints(client):
    r = client.post("/api/query", json={"query": "學而時習之"}).json()
    urn = r["groups"][0]["hits"][0]["urn"]
    ctx = client.get(f"/api/context/{urn}").json()
    assert ctx["logical_passage"] == "1.1"
    assert len(ctx["passages"]) >= 1
    p = client.get(f"/api/passages/{urn}").json()
    assert "學而時習之" in p["quote"]


def test_error_codes(client):
    empty = client.post("/api/query", json={"query": "  "})
    assert empty.status_code == 400
    assert empty.json()["code"] == "E-001"
    assert client.get("/api/context/urn:cts:textimonium:analects.confucian_analects.analects-zh-original:99.99").status_code == 404


def test_refusal_reason_short_query_no_hit(client):
    """短词降级后无命中，原因应为 DEGRADED_NO_HIT，而不是借用超时语义。"""
    r = client.post("/api/query", json={"query": "缠"}).json()
    assert r["status"] == "refusal"
    assert r["reason"] == "DEGRADED_NO_HIT"
    assert r["gap_recorded"] is True

    gaps = client.get("/api/gaps?limit=5").json()["items"]
    assert gaps[0]["raw_query"] == "缠"
    assert gaps[0]["reason"] == "DEGRADED_NO_HIT"
