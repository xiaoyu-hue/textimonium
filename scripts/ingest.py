#!/usr/bin/env python3
"""导入示例语料与主题坐标映射。用法：python scripts/ingest.py [--db path]"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters.parsers.analects import parse_en, parse_zh
from adapters.sqlite.connection import connect, init_db
from adapters.sqlite.corpus_repo import SqliteCorpusRepository
from core.domain.models import ExpressionType, LicenseStatus, Stance, WorkUrn
from core.domain.urn import build_urn, parse_target_ref
from core.services.ingestion import IngestBatch, LicenseRow, ingest

WORK_ID = "confucian_analects"
AUTHOR = "Confucius"
LCC_CLASS = "PL2470"
WORK_URN = WorkUrn("textimonium", "analects", WORK_ID)


def load_licenses(path: Path) -> dict[str, LicenseRow]:
    rows: dict[str, LicenseRow] = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            rows[r["expression_id"]] = LicenseRow(
                expression_id=r["expression_id"],
                work_title=r["work_title"],
                expression_type=ExpressionType(r["expression_type"]),
                language=r["language"],
                translator=r["translator"] or None,
                edition=r["edition"],
                license_status=LicenseStatus(r["license_status"]),
                jurisdiction=r["jurisdiction"],
                license_evidence=r["license_evidence"],
                source_url=r["source_url"] or None,
                checked_at=r["checked_at"],
                checked_by=r["checked_by"],
            )
    return rows


def load_topic_maps(conn, topic_dir: Path, work_urn: WorkUrn = WORK_URN) -> int:
    count = 0
    for path in sorted(topic_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for item in data["coordinates"]:
            expr_id, logical = parse_target_ref(item["target_ref"])
            urn = str(
                build_urn(
                    work_urn.namespace, work_urn.textgroup, work_urn.work, expr_id, logical
                )
            )
            cur = conn.execute(
                "INSERT INTO topic_coordinates"
                "(canonical_topic, stance, urn, target_ref, rationale, review_status) "
                "VALUES (?,?,?,?,?,?)",
                (
                    item["canonical_topic"],
                    Stance(item["stance"]).value,
                    urn,
                    item["target_ref"],
                    item["rationale"],
                    item["review_status"],
                ),
            )
            topic_id = cur.lastrowid
            for alias in item["aliases"]:
                conn.execute(
                    "INSERT OR IGNORE INTO topic_aliases(topic_id, alias_text, alias_type) "
                    "VALUES (?,?,?)",
                    (topic_id, alias["alias_text"], alias["alias_type"]),
                )
            count += 1
    return count


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default=str(ROOT / "textimonium.db"))
    parser.add_argument("--refresh-topics", action="store_true")
    args = parser.parse_args(argv)

    corpora = ROOT / "corpora"
    licenses = load_licenses(corpora / "LICENSES.csv")
    zh = parse_zh((corpora / "sample_book" / "analects_zh_original.txt").read_text(encoding="utf-8"))
    en = parse_en((corpora / "sample_book" / "analects_en_legge.txt").read_text(encoding="utf-8"))

    passages = {
        "analects-zh-original": zh.passages,
        "analects-en-legge": en.passages,
    }
    common = sorted({k for k, _ in zh.passages} & {k for k, _ in en.passages})
    alignments = [(k, "analects-zh-original", "analects-en-legge") for k in common]

    batch = IngestBatch(
        batch_id="analects-gutenberg-v1",
        work_id=WORK_ID,
        author=AUTHOR,
        lcc_class=LCC_CLASS,
        licenses=licenses,
        passages=passages,
        alignments=alignments,
        work_urn=WORK_URN,
    )
    conn = connect(args.db)
    try:
        init_db(conn)
        with conn:
            repo = SqliteCorpusRepository(conn)
            stats = ingest(batch, repo)
            if stats["skipped"] == 0 or args.refresh_topics:
                conn.execute("DELETE FROM topic_aliases")
                conn.execute("DELETE FROM topic_coordinates")
                topics = load_topic_maps(conn, corpora / "topic_maps", repo.get_work_urn(WORK_ID))
            else:
                topics = 0
        print(f"导入完成：{stats}，对齐 {len(alignments)} 条，主题坐标 {topics} 条")
        print(f"数据库：{args.db}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
