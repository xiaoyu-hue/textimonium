"""主题坐标索引实现（数据来自 topic_coordinates 与 topic_aliases 表）。"""

from __future__ import annotations

import sqlite3

from core.domain.models import Stance, TopicCoordinate


class SqliteTopicIndex:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def all_approved(self) -> list[TopicCoordinate]:
        rows = self.conn.execute(
            "SELECT * FROM topic_coordinates WHERE review_status='approved' ORDER BY topic_id"
        ).fetchall()
        return [self._to_topic(r) for r in rows]

    def lookup(self, query: str) -> list[TopicCoordinate]:
        """先按精确/问题/关键词别名命中主题，再返回该主题下全部已审核坐标。"""
        q = query.strip()
        if not q:
            return []
        escaped_q = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        rows = self.conn.execute(
            "SELECT DISTINCT t.topic_id, t.canonical_topic, "
            "CASE a.alias_type WHEN 'exact' THEN 0 WHEN 'question' THEN 1 ELSE 2 END AS rank "
            "FROM topic_coordinates t JOIN topic_aliases a ON a.topic_id = t.topic_id "
            "WHERE t.review_status='approved' "
            "AND (a.alias_text = ? OR ? LIKE '%' || a.alias_text || '%' ESCAPE '\\') "
            "ORDER BY rank ASC, t.topic_id ASC",
            (q, escaped_q),
        ).fetchall()
        if not rows:
            return []
        topic_ids = [r["topic_id"] for r in rows]
        ph = ",".join("?" for _ in topic_ids)
        canonical = [
            r["canonical_topic"]
            for r in self.conn.execute(
                f"SELECT DISTINCT canonical_topic FROM topic_coordinates WHERE topic_id IN ({ph})",
                topic_ids,
            ).fetchall()
        ]
        c_ph = ",".join("?" for _ in canonical)
        coords = self.conn.execute(
            f"SELECT * FROM topic_coordinates WHERE review_status='approved' "
            f"AND canonical_topic IN ({c_ph}) ORDER BY topic_id",
            canonical,
        ).fetchall()
        return [self._to_topic(r) for r in coords]

    @staticmethod
    def _to_topic(row: sqlite3.Row) -> TopicCoordinate:
        return TopicCoordinate(
            topic_id=row["topic_id"],
            canonical_topic=row["canonical_topic"],
            stance=Stance(row["stance"]),
            urn=row["urn"],
            target_ref=row["target_ref"],
            rationale=row["rationale"],
            review_status=row["review_status"],
        )
