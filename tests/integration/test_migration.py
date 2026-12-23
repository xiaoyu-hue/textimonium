"""schema 版本迁移：版本号推进、旧数据语义修正、重复执行安全。"""

from adapters.sqlite.connection import (
    SCHEMA_VERSION,
    connect,
    init_db,
    load_migrations,
)


def _legacy_v1_db(conn):
    conn.executescript(
        """
        CREATE TABLE gap_records (
            gap_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_query  TEXT NOT NULL,
            route      TEXT NOT NULL,
            reason     TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE TABLE schema_meta (
            version    INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        INSERT INTO schema_meta(version) VALUES (1);
        INSERT INTO gap_records(raw_query, route, reason)
            VALUES ('學', 'fragment', 'DEGRADED_TIMEOUT');
        INSERT INTO gap_records(raw_query, route, reason)
            VALUES ('近义改写', 'concept', 'NO_VERBATIM_EVIDENCE');
        """
    )
    conn.commit()


def test_migration_scripts_cover_declared_schema_version():
    assert max(load_migrations()) == SCHEMA_VERSION


def test_v1_gap_reason_migrated_to_degraded_no_hit(tmp_path):
    conn = connect(tmp_path / "legacy.db")
    try:
        _legacy_v1_db(conn)
        init_db(conn)

        rows = conn.execute(
            "SELECT raw_query, reason FROM gap_records ORDER BY gap_id"
        ).fetchall()
        assert [r["reason"] for r in rows] == ["DEGRADED_NO_HIT", "NO_VERBATIM_EVIDENCE"]
        version = conn.execute("SELECT MAX(version) AS v FROM schema_meta").fetchone()["v"]
        assert version == SCHEMA_VERSION
    finally:
        conn.close()


def test_migration_is_idempotent(tmp_path):
    conn = connect(tmp_path / "again.db")
    try:
        init_db(conn)
        init_db(conn)
        versions = [
            r["version"]
            for r in conn.execute("SELECT version FROM schema_meta ORDER BY version")
        ]
        assert versions == list(range(1, SCHEMA_VERSION + 1))
    finally:
        conn.close()
