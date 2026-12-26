"""真实三作品语料共存时的导入、坐标隔离与对勘测试。"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from apps.api.main import create_app
from scripts.ingest import main as run_ingest

ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.fixture
def client(tmp_path):
    db = tmp_path / "t.db"
    run_ingest(["--db", str(db)])
    return TestClient(create_app(db))


def _all_hits(result):
    return [h for g in result.get("groups", []) for h in g["hits"]]


def test_catalog_and_health_three_works(client):
    assert client.get("/api/health").json()["passages"] == 1393
    works = {w["work_id"]: w for w in client.get("/api/catalog").json()["works"]}
    assert set(works) == {"confucian_analects", "dao_de_jing", "mencius"}
    assert works["dao_de_jing"]["canonical_title"] == "道德經"
    assert works["dao_de_jing"]["urn_textgroup"] == "tao"
    assert works["mencius"]["canonical_title"] == "孟子"
    assert works["mencius"]["urn_textgroup"] == "mencius"


def test_mencius_query_has_own_urn_and_no_fake_counterpart(client):
    r = client.post("/api/query", json={"query": "民為貴"}).json()
    hits = _all_hits(r)
    assert hits
    zh = next(h for h in hits if h["expression_id"] == "mencius-zh-original")
    assert zh["urn"].startswith("urn:cts:textimonium:mencius.mencius.mencius-zh-original:14.14")
    assert "民為貴，社稷次之，君為輕" in zh["quote"]
    assert zh["counterparts"] == []


def test_gap_driven_mencius_queries_do_not_pollute_other_works(client):
    for query, ref in [("浩然之氣", "3.2"), ("富貴不能淫", "6.2"), ("得道者多助", "4.1")]:
        hits = _all_hits(client.post("/api/query", json={"query": query}).json())
        assert any(
            h["expression_id"] == "mencius-zh-original" and h["logical_passage"] == ref
            for h in hits
        )
        assert all(
            h["urn"].startswith("urn:cts:textimonium:mencius.")
            for h in hits
            if h["expression_id"] == "mencius-zh-original"
        )
    assert client.post("/api/query", json={"query": "逍遙遊"}).json()["status"] == "refusal"


def test_tao_query_has_own_urn_and_counterpart_only(client):
    r = client.post("/api/query", json={"query": "道可道"}).json()
    hits = _all_hits(r)
    assert hits
    zh = next(h for h in hits if h["expression_id"] == "tao-zh-original")
    assert zh["urn"].startswith("urn:cts:textimonium:tao.dao_de_jing.tao-zh-original:1")
    assert [c["expression_id"] for c in zh["counterparts"]] == ["tao-en-legge"]
    assert "The Tao that can be trodden" in zh["counterparts"][0]["quote"]


def test_analects_query_not_polluted_by_tao(client):
    r = client.post("/api/query", json={"query": "學而時習之"}).json()
    hits = _all_hits(r)
    assert hits
    assert all(h["urn"].startswith("urn:cts:textimonium:analects.") for h in hits)
    assert all(
        c["expression_id"].startswith("analects-")
        for h in hits
        for c in h["counterparts"]
    )


def test_context_respects_chapter_boundaries(client):
    ctx = client.get(
        "/api/context/urn:cts:textimonium:mencius.mencius.mencius-zh-original:4.1"
    ).json()
    assert ctx["scope"] == "4"
    assert [p["logical_passage"] for p in ctx["passages"]] == ["4.1", "4.2"]

    ctx = client.get(
        "/api/context/urn:cts:textimonium:analects.confucian_analects.analects-zh-original:2.1"
    ).json()
    assert ctx["scope"] == "2"
    assert all(p["logical_passage"].startswith("2.") for p in ctx["passages"])

    ctx = client.get(
        "/api/context/urn:cts:textimonium:tao.dao_de_jing.tao-zh-original:1"
    ).json()
    assert ctx["scope"] is None
    assert [p["logical_passage"] for p in ctx["passages"]] == ["1", "2"]


def test_simplified_tao_topic_and_refusal(client):
    r = client.post("/api/query", json={"query": "无为"}).json()
    hits = _all_hits(r)
    assert hits
    assert hits[0]["expression_id"] == "tao-zh-original"
    assert hits[0]["quote"].startswith("天下皆知美之為美")
    assert client.post("/api/query", json={"query": "量子纠缠实验验证"}).json()["status"] == "refusal"
