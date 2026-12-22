"""SQLite 连接与初始化。"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from core.domain.errors import DatabaseUnavailableError

SCHEMA_VERSION = 1
MIN_SQLITE = (3, 34, 0)


def connect(db_path: str | Path) -> sqlite3.Connection:
    """打开本机数据库，校验 SQLite 版本与基础编译选项。"""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if sqlite3.sqlite_version_info < MIN_SQLITE:
        raise DatabaseUnavailableError(
            f"SQLite 需要 >= 3.34.0，当前 {sqlite3.sqlite_version}"
        )
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """幂等执行 schema 并记录版本号。"""
    schema_path = Path(__file__).with_name("schema.sql")
    conn.executescript(schema_path.read_text(encoding="utf-8"))
    row = conn.execute("SELECT MAX(version) AS v FROM schema_meta").fetchone()
    current = row["v"] if row and row["v"] is not None else 0
    if current < SCHEMA_VERSION:
        conn.execute("INSERT INTO schema_meta(version) VALUES (?)", (SCHEMA_VERSION,))
    conn.commit()
