"""SQLite FTS5 trigram 检索与 1 至 2 字 LIKE 降级实现。"""

from __future__ import annotations

import sqlite3

from core.ports.retriever import FragmentCandidate


class SqliteRetriever:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def search_fragment(
        self, query: str, expression_ids: list[str], limit: int = 20
    ) -> list[FragmentCandidate]:
        query = query.strip()
        if not query or not expression_ids:
            return []
        e_ph = ",".join("?" for _ in expression_ids)
        if len(query) >= 3:
            escaped = query.replace('"', '""')
            sql = (
                f"SELECT p.passage_id, p.expression_id, p.logical_passage, p.body, p.char_start "
                f"FROM passages_fts f JOIN passages p ON p.passage_id = f.rowid "
                f"WHERE passages_fts MATCH ? AND p.expression_id IN ({e_ph}) "
                f"ORDER BY bm25(passages_fts) LIMIT ?"
            )
            rows = self.conn.execute(sql, (f'"{escaped}"', *expression_ids, limit)).fetchall()
            degraded = False
        else:
            like = "%" + query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
            sql = (
                f"SELECT passage_id, expression_id, logical_passage, body, char_start "
                f"FROM passages WHERE body LIKE ? ESCAPE '\\' AND expression_id IN ({e_ph}) "
                f"ORDER BY passage_id LIMIT ?"
            )
            rows = self.conn.execute(sql, (like, *expression_ids, limit)).fetchall()
            degraded = True
        return [
            FragmentCandidate(
                passage_id=r["passage_id"],
                expression_id=r["expression_id"],
                logical_passage=r["logical_passage"],
                body=r["body"],
                char_start=r["char_start"],
                degraded=degraded,
            )
            for r in rows
        ]
