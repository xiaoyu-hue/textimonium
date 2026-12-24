"""引文导出接口契约测试。"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from apps.api.main import create_app
from scripts.ingest import main as run_ingest


@pytest.fixture
def client(tmp_path):
    db = tmp_path / "t.db"
    run_ingest(["--db", str(db)])
    return TestClient(create_app(db))


def _analects_urn(client):
    r = client.post("/api/query", json={"query": "學而時習之"}).json()
    return r["groups"][0]["hits"][0]["urn"]


@pytest.mark.parametrize("style", ["plain", "gbt7714", "bibtex", "markdown"])
def test_cite_endpoint_styles(client, style):
    urn = _analects_urn(client)
    r = client.get(f"/api/cite/{urn}?style={style}")
    assert r.status_code == 200
    body = r.json()
    assert body["style"] == style
    if style in ("plain", "markdown"):
        assert "學而時習之" in body["text"]
    assert urn in body["text"]


def test_cite_invalid_style_and_out_of_range_offset(client):
    urn = _analects_urn(client)
    bad = client.get(f"/api/cite/{urn}?style=apa")
    assert bad.status_code == 400
    assert bad.json()["code"] == "E-001"
    out = client.get("/api/cite/urn:cts:textimonium:analects.confucian_analects.analects-zh-original:1.1@999-1003")
    assert out.status_code == 400
    assert out.json()["code"] == "E-002"


def test_char_offset_preserved_on_passage_and_cite(client):
    urn = _analects_urn(client)
    passage = client.get(f"/api/passages/{urn}").json()
    cited = client.get(f"/api/cite/{urn}?style=plain").json()
    assert passage["urn"] == urn
    assert passage["char_start"] == 4
    assert passage["char_end"] == 9
    assert passage["quote"] == "學而時習之"
    assert urn in cited["text"]
    assert "學而時習之" in cited["text"]


def test_cite_available_in_public_demo(tmp_path):
    db = tmp_path / "t.db"
    run_ingest(["--db", str(db)])
    client = TestClient(create_app(db, public_demo=True))
    r = client.post("/api/query", json={"query": "道可道"}).json()
    urn = r["groups"][0]["hits"][0]["urn"]
    cited = client.get(f"/api/cite/{urn}")
    assert cited.status_code == 200
    assert "道可道，非常道" in cited.json()["text"]
