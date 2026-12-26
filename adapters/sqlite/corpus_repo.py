"""语料仓储的 SQLite 实现。"""

from __future__ import annotations

import sqlite3

from core.domain.models import Expression, ExpressionType, LicenseStatus, Passage, Stance, TopicCoordinate, WorkUrn
from core.services.chapter import sibling_window


class SqliteCorpusRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def get_expression(self, expression_id: str) -> Expression | None:
        row = self.conn.execute(
            "SELECT * FROM expressions WHERE expression_id = ?", (expression_id,)
        ).fetchone()
        return None if row is None else self._to_expression(row)

    def get_work_title(self, work_id: str) -> str:
        row = self.conn.execute(
            "SELECT canonical_title FROM works WHERE work_id = ?", (work_id,)
        ).fetchone()
        return row["canonical_title"] if row is not None else work_id

    def get_work_urn(self, work_id: str) -> WorkUrn:
        row = self.conn.execute(
            "SELECT urn_namespace, urn_textgroup, urn_work FROM works WHERE work_id = ?",
            (work_id,),
        ).fetchone()
        if row is None:
            return WorkUrn("textimonium", work_id, work_id)
        return WorkUrn(
            row["urn_namespace"] or "textimonium",
            row["urn_textgroup"] or work_id,
            row["urn_work"] or work_id,
        )

    def list_expressions(self) -> list[Expression]:
        rows = self.conn.execute("SELECT * FROM expressions ORDER BY expression_id").fetchall()
        return [self._to_expression(r) for r in rows]

    def get_full_text(self, expression_id: str) -> str:
        row = self.conn.execute(
            "SELECT full_text FROM expressions WHERE expression_id = ?", (expression_id,)
        ).fetchone()
        return "" if row is None or row["full_text"] is None else row["full_text"]

    def set_full_text(self, expression_id: str, full_text: str) -> None:
        from hashlib import sha256

        digest = sha256(full_text.encode("utf-8")).hexdigest()
        self.conn.execute(
            "UPDATE expressions SET full_text=?, full_text_len=?, full_text_sha256=? "
            "WHERE expression_id=?",
            (full_text, len(full_text), digest, expression_id),
        )

    def get_passage_by_logical(self, expression_id: str, logical_passage: str) -> Passage | None:
        row = self.conn.execute(
            "SELECT * FROM passages WHERE expression_id=? AND logical_passage=?",
            (expression_id, logical_passage),
        ).fetchone()
        return None if row is None else self._to_passage(row)

    def get_passages_by_logical(
        self, expression_ids: list[str], logical_passages: list[str]
    ) -> list[Passage]:
        if not expression_ids or not logical_passages:
            return []
        e_ph = ",".join("?" for _ in expression_ids)
        p_ph = ",".join("?" for _ in logical_passages)
        rows = self.conn.execute(
            f"SELECT * FROM passages WHERE expression_id IN ({e_ph}) "
            f"AND logical_passage IN ({p_ph}) ORDER BY expression_id, passage_id",
            (*expression_ids, *logical_passages),
        ).fetchall()
        return [self._to_passage(r) for r in rows]

    def get_context(self, expression_id: str, logical_passage: str, radius: int = 1) -> list[Passage]:
        rows = self.conn.execute(
            "SELECT * FROM passages WHERE expression_id=? ORDER BY passage_id",
            (expression_id,),
        ).fetchall()
        items = [self._to_passage(r) for r in rows]
        window = set(sibling_window([p.logical_passage for p in items], logical_passage, radius))
        return [p for p in items if p.logical_passage in window]

    def list_logical_passages(self, expression_id: str) -> list[str]:
        rows = self.conn.execute(
            "SELECT logical_passage FROM passages WHERE expression_id=? ORDER BY passage_id",
            (expression_id,),
        ).fetchall()
        return [r["logical_passage"] for r in rows]

    def get_counterparts(
        self,
        logical_passage: str,
        exclude_expression_id: str,
        work_id: str | None = None,
    ) -> list[Passage]:
        """同逻辑坐标的对照段落；提供 work_id 时限定同一作品，防止跨书串扰。"""
        rows = self.conn.execute(
            "SELECT p.* FROM passages p "
            "JOIN expressions e ON e.expression_id = p.expression_id "
            "WHERE p.logical_passage=? AND p.expression_id<>? "
            "AND (? IS NULL OR e.work_id = ?) "
            "ORDER BY p.expression_id",
            (logical_passage, exclude_expression_id, work_id, work_id),
        ).fetchall()
        return [self._to_passage(r) for r in rows]

    def upsert_work(
        self,
        work_id: str,
        title: str,
        author: str,
        lcc_class: str | None,
        urn: WorkUrn | None = None,
    ) -> None:
        prefix = urn or WorkUrn("textimonium", work_id, work_id)
        self.conn.execute(
            "INSERT INTO works(work_id, canonical_title, author, lcc_class, "
            "urn_namespace, urn_textgroup, urn_work) VALUES (?,?,?,?,?,?,?) "
            "ON CONFLICT(work_id) DO UPDATE SET canonical_title=excluded.canonical_title, "
            "author=excluded.author, lcc_class=excluded.lcc_class, "
            "urn_namespace=excluded.urn_namespace, urn_textgroup=excluded.urn_textgroup, "
            "urn_work=excluded.urn_work",
            (work_id, title, author, lcc_class, prefix.namespace, prefix.textgroup, prefix.work),
        )

    def upsert_expression(self, expression: Expression) -> None:
        self.conn.execute(
            "INSERT INTO expressions(expression_id, work_id, language, expression_type, "
            "translator, edition_note, license_status, license_evidence, source_url) "
            "VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(expression_id) DO UPDATE SET "
            "language=excluded.language, expression_type=excluded.expression_type, "
            "translator=excluded.translator, edition_note=excluded.edition_note, "
            "license_status=excluded.license_status, license_evidence=excluded.license_evidence, "
            "source_url=excluded.source_url",
            (
                expression.expression_id,
                expression.work_id,
                expression.language,
                expression.expression_type.value,
                expression.translator,
                expression.edition_note,
                expression.license_status.value,
                expression.license_evidence,
                expression.source_url,
            ),
        )

    def replace_passages(self, expression_id: str, passages: list[Passage]) -> None:
        self.conn.execute("DELETE FROM passages WHERE expression_id=?", (expression_id,))
        self.conn.executemany(
            "INSERT INTO passages(expression_id, logical_passage, body, char_start, char_end) "
            "VALUES (?,?,?,?,?)",
            [
                (p.expression_id, p.logical_passage, p.body, p.char_start, p.char_end)
                for p in passages
            ],
        )

    def upsert_alignment(
        self,
        logical_passage: str,
        source_expression_id: str,
        target_expression_id: str,
        confidence: float,
        reviewed_by: str | None,
    ) -> None:
        self.conn.execute(
            "INSERT INTO alignments(logical_passage, source_expression_id, target_expression_id, "
            "confidence, reviewed_by) VALUES (?,?,?,?,?) ON CONFLICT DO NOTHING",
            (logical_passage, source_expression_id, target_expression_id, confidence, reviewed_by),
        )

    def add_audit(self, batch_id: str, step: str, input_hash: str, action: str, detail: str) -> None:
        self.conn.execute(
            "INSERT INTO ingest_audits(batch_id, step, input_hash, action, detail) VALUES (?,?,?,?,?)",
            (batch_id, step, input_hash, action, detail),
        )

    def has_batch(self, batch_id: str, input_hash: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM ingest_audits WHERE batch_id=? AND input_hash=? AND action='done' LIMIT 1",
            (batch_id, input_hash),
        ).fetchone()
        return row is not None

    def record_gap(self, raw_query: str, route: str, reason: str) -> None:
        self.conn.execute(
            "INSERT INTO gap_records(raw_query, route, reason) VALUES (?,?,?)",
            (raw_query, route, reason),
        )
        self.conn.commit()

    def list_gaps(self, limit: int = 100) -> list[dict[str, object]]:
        rows = self.conn.execute(
            "SELECT gap_id, raw_query, route, reason, created_at FROM gap_records "
            "ORDER BY gap_id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]

    def list_all_gaps(self, limit: int = 10000) -> list[dict[str, object]]:
        """供维护者聚合与导出，带硬上限防止全表无限读取。"""
        rows = self.conn.execute(
            "SELECT gap_id, raw_query, route, reason, created_at FROM gap_records "
            "ORDER BY gap_id ASC LIMIT ?",
            (min(max(limit, 1), 100000),),
        ).fetchall()
        return [dict(r) for r in rows]

    def list_ingest_audits(self, limit: int = 200) -> list[dict[str, object]]:
        rows = self.conn.execute(
            "SELECT audit_id, batch_id, step, input_hash, action, detail, created_at "
            "FROM ingest_audits ORDER BY audit_id DESC LIMIT ?",
            (min(max(limit, 1), 1000),),
        ).fetchall()
        return [dict(r) for r in rows]

    def list_topic_aliases(self) -> list[str]:
        rows = self.conn.execute("SELECT alias_text FROM topic_aliases ORDER BY alias_text").fetchall()
        return [str(r["alias_text"]) for r in rows]

    def get_schema_version(self) -> int:
        row = self.conn.execute("SELECT MAX(version) AS v FROM schema_meta").fetchone()
        return int(row["v"]) if row and row["v"] is not None else 0

    def set_schema_version(self, version: int) -> None:
        self.conn.execute("INSERT OR IGNORE INTO schema_meta(version) VALUES (?)", (version,))
        self.conn.commit()

    def list_topics(self) -> list[TopicCoordinate]:
        rows = self.conn.execute(
            "SELECT * FROM topic_coordinates WHERE review_status='approved' ORDER BY topic_id"
        ).fetchall()
        return [
            TopicCoordinate(
                topic_id=r["topic_id"],
                canonical_topic=r["canonical_topic"],
                stance=Stance(r["stance"]),
                urn=r["urn"],
                target_ref=r["target_ref"],
                rationale=r["rationale"],
                review_status=r["review_status"],
            )
            for r in rows
        ]

    @staticmethod
    def _to_expression(row: sqlite3.Row) -> Expression:
        return Expression(
            expression_id=row["expression_id"],
            work_id=row["work_id"],
            language=row["language"],
            expression_type=ExpressionType(row["expression_type"]),
            edition_note=row["edition_note"],
            license_status=LicenseStatus(row["license_status"]),
            license_evidence=row["license_evidence"],
            translator=row["translator"],
            source_url=row["source_url"],
        )

    @staticmethod
    def _to_passage(row: sqlite3.Row) -> Passage:
        return Passage(
            passage_id=row["passage_id"],
            expression_id=row["expression_id"],
            logical_passage=row["logical_passage"],
            body=row["body"],
            char_start=row["char_start"],
            char_end=row["char_end"],
        )
