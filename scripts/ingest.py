#!/usr/bin/env python3
"""导入全部已核验授权的语料与主题坐标映射。用法：python scripts/ingest.py [--db path]"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters.parsers.analects import parse_en as parse_analects_en
from adapters.parsers.analects import parse_zh as parse_analects_zh
from adapters.parsers.mencius import parse_zh as parse_mencius_zh
from adapters.parsers.tao import parse_en as parse_tao_en
from adapters.parsers.tao import parse_zh as parse_tao_zh
from adapters.sqlite.connection import connect, init_db
from adapters.sqlite.corpus_repo import SqliteCorpusRepository
from core.domain.models import ExpressionType, LicenseStatus, Stance, WorkUrn
from core.domain.urn import build_urn, parse_target_ref
from core.services.ingestion import IngestBatch, LicenseRow, ingest


@dataclass(frozen=True)
class BookSpec:
    batch_id: str
    work_id: str
    author: str
    lcc_class: str | None
    work_urn: WorkUrn
    passages: dict[str, list[tuple[str, str]]]
    alignments: list[tuple[str, str, str]]
    topic_file: str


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


def load_topic_map(conn, path: Path, work_urn: WorkUrn) -> int:
    count = 0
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


def _book(
    *,
    batch_id: str,
    work_id: str,
    author: str,
    lcc_class: str,
    textgroup: str,
    zh_expr: str,
    en_expr: str,
    zh_passages: list[tuple[str, str]],
    en_passages: list[tuple[str, str]],
    topic_file: str,
) -> BookSpec:
    common = sorted({k for k, _ in zh_passages} & {k for k, _ in en_passages})
    return BookSpec(
        batch_id=batch_id,
        work_id=work_id,
        author=author,
        lcc_class=lcc_class,
        work_urn=WorkUrn("textimonium", textgroup, work_id),
        passages={zh_expr: zh_passages, en_expr: en_passages},
        alignments=[(k, zh_expr, en_expr) for k in common],
        topic_file=topic_file,
    )


def all_books(corpora: Path) -> list[BookSpec]:
    zh = parse_analects_zh((corpora / "sample_book" / "analects_zh_original.txt").read_text(encoding="utf-8"))
    en = parse_analects_en((corpora / "sample_book" / "analects_en_legge.txt").read_text(encoding="utf-8"))
    analects = _book(
        batch_id="analects-gutenberg-v1",
        work_id="confucian_analects",
        author="Confucius",
        lcc_class="PL2470",
        textgroup="analects",
        zh_expr="analects-zh-original",
        en_expr="analects-en-legge",
        zh_passages=zh.passages,
        en_passages=en.passages,
        topic_file="analects.json",
    )
    tao_zh = parse_tao_zh((corpora / "tao" / "tao_zh_original.txt").read_text(encoding="utf-8"))
    tao_en = parse_tao_en((corpora / "tao" / "tao_en_legge.txt").read_text(encoding="utf-8"))
    tao = _book(
        batch_id="tao-gutenberg-v1",
        work_id="dao_de_jing",
        author="Laozi",
        lcc_class="BL1900",
        textgroup="tao",
        zh_expr="tao-zh-original",
        en_expr="tao-en-legge",
        zh_passages=tao_zh.passages,
        en_passages=tao_en.passages,
        topic_file="tao.json",
    )
    mencius_zh = parse_mencius_zh(
        (corpora / "mencius" / "mencius_zh_original.txt").read_text(encoding="utf-8")
    )
    # 《孟子》本版仅收录中文原本（Gutenberg #24178），未取得可逐段核验的公版英译，
    # 因此 alignments 为空；INV-2 要求有译本时分列，不虚构对勘表达。
    mencius = BookSpec(
        batch_id="mencius-gutenberg-v1",
        work_id="mencius",
        author="Mencius",
        lcc_class="B",
        work_urn=WorkUrn("textimonium", "mencius", "mencius"),
        passages={"mencius-zh-original": mencius_zh.passages},
        alignments=[],
        topic_file="mencius.json",
    )
    return [analects, tao, mencius]


def _refresh_topics_for_work(conn, work_urn: WorkUrn, path: Path) -> int:
    prefix = f"urn:cts:{work_urn.namespace}:{work_urn.textgroup}.{work_urn.work}.%"
    conn.execute(
        "DELETE FROM topic_aliases WHERE topic_id IN "
        "(SELECT topic_id FROM topic_coordinates WHERE urn LIKE ?)",
        (prefix,),
    )
    conn.execute("DELETE FROM topic_coordinates WHERE urn LIKE ?", (prefix,))
    return load_topic_map(conn, path, work_urn)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default=str(ROOT / "textimonium.db"))
    parser.add_argument("--refresh-topics", action="store_true")
    args = parser.parse_args(argv)

    corpora = ROOT / "corpora"
    licenses = load_licenses(corpora / "LICENSES.csv")
    conn = connect(args.db)
    try:
        init_db(conn)
        with conn:
            repo = SqliteCorpusRepository(conn)
            for book in all_books(corpora):
                selected = {eid: licenses[eid] for eid in book.passages}
                batch = IngestBatch(
                    batch_id=book.batch_id,
                    work_id=book.work_id,
                    author=book.author,
                    lcc_class=book.lcc_class,
                    licenses=selected,
                    passages=book.passages,
                    alignments=book.alignments,
                    work_urn=book.work_urn,
                )
                stats = ingest(batch, repo)
                if stats["skipped"] == 0 or args.refresh_topics:
                    topics = _refresh_topics_for_work(
                        conn,
                        repo.get_work_urn(book.work_id),
                        corpora / "topic_maps" / book.topic_file,
                    )
                else:
                    topics = 0
                print(f"[{book.work_id}] 导入：{stats}，对齐 {len(book.alignments)} 条，主题坐标 {topics} 条")
        print(f"数据库：{args.db}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
