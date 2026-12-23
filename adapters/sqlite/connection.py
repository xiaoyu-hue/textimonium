"""SQLite 连接与初始化。"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from core.domain.errors import DatabaseUnavailableError

SCHEMA_VERSION = 2
MIN_SQLITE = (3, 34, 0)
MIGRATIONS_DIR = Path(__file__).with_name("migrations")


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


def load_migrations(directory: Path | None = None) -> dict[int, str]:
    """读取 `migrations/NNN_name.sql`，返回「版本号 → SQL 脚本」。

    文件名前缀即目标版本号；版本号必须唯一，缺前缀或重复均视为部署错误。
    迁移只追加不修改：已发布的脚本改了会让新老库分叉。
    """
    root = directory or MIGRATIONS_DIR
    scripts: dict[int, str] = {}
    for path in sorted(root.glob("*.sql")):
        prefix = path.stem.split("_", 1)[0]
        if not prefix.isdigit():
            raise DatabaseUnavailableError(f"迁移文件名缺少版本前缀：{path.name}")
        version = int(prefix)
        if version in scripts:
            raise DatabaseUnavailableError(f"迁移版本号重复：{version}")
        scripts[version] = path.read_text(encoding="utf-8")
    return scripts


def init_db(conn: sqlite3.Connection) -> None:
    """幂等执行 schema，并按版本顺序应用尚未执行的迁移脚本。"""
    schema_path = Path(__file__).with_name("schema.sql")
    conn.executescript(schema_path.read_text(encoding="utf-8"))
    row = conn.execute("SELECT MAX(version) AS v FROM schema_meta").fetchone()
    current = row["v"] if row and row["v"] is not None else 0
    migrations = load_migrations()
    for version in range(current + 1, SCHEMA_VERSION + 1):
        script = migrations.get(version)
        if script is not None:
            conn.executescript(script)
        conn.execute("INSERT INTO schema_meta(version) VALUES (?)", (version,))
    conn.commit()
