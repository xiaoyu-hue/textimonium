"""公网只读演示模式的隔离契约测试。"""

from pathlib import Path

from fastapi.testclient import TestClient

from adapters.sqlite.connection import connect
from apps.api.main import create_app
from scripts.ingest import main as run_ingest


def _db(tmp_path: Path) -> Path:
    db = tmp_path / "t.db"
    run_ingest(["--db", str(db)])
    return db


def test_public_demo_hides_admin_routes_and_gap_storage(tmp_path):
    db = _db(tmp_path)
    client = TestClient(create_app(db, public_demo=True))
    assert client.get("/api/health").json()["passages"] == 1133
    assert client.get("/api/catalog").status_code == 200
    assert client.post("/api/query", json={"query": "道可道"}).json()["status"] == "ok"
    assert client.get("/api/gaps").status_code == 404
    assert client.post("/api/admin/ingest").status_code == 404

    refusal = client.post("/api/query", json={"query": "量子纠缠实验验证"}).json()
    assert refusal["status"] == "refusal"
    assert refusal["gap_recorded"] is False
    conn = connect(db)
    try:
        assert conn.execute("SELECT count(*) FROM gap_records").fetchone()[0] == 0
    finally:
        conn.close()


def test_default_local_mode_keeps_gap_and_admin_routes(tmp_path):
    db = _db(tmp_path)
    client = TestClient(create_app(db))
    assert client.get("/api/gaps").status_code == 200
    assert client.post("/api/admin/ingest").status_code == 200
    refusal = client.post("/api/query", json={"query": "量子纠缠实验验证"}).json()
    assert refusal["gap_recorded"] is True
