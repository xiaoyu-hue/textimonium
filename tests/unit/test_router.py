"""V0.3 可选本地模型路由闸门单测。"""

from __future__ import annotations

import pytest

from apps.router import load_optional_router
from apps.router.contract import guarded_hits
from apps.router.local_http import LocalHttpRouter
from adapters.sqlite.connection import connect, init_db
from adapters.sqlite.corpus_repo import SqliteCorpusRepository


@pytest.mark.parametrize("url", ["https://api.example.com/v1", "http://10.0.0.5:8000/suggest", "ftp://127.0.0.1/x"])
def test_local_http_router_rejects_non_loopback(url):
    with pytest.raises(ValueError):
        LocalHttpRouter(url)


def test_default_router_is_disabled(monkeypatch):
    monkeypatch.delenv("TEXTIMONIUM_ROUTER", raising=False)
    assert load_optional_router() is None


def test_guarded_hits_rejects_invalid_urns(tmp_path):
    conn = connect(tmp_path / "t.db")
    try:
        init_db(conn)
        corpus = SqliteCorpusRepository(conn)
        assert guarded_hits(["not-a-urn", "urn:cts:textimonium:analects.confucian_analects.missing:1.1"], corpus) == []
    finally:
        conn.close()
