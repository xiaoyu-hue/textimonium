#!/usr/bin/env python3
"""本地查询基准脚本：100 条真实查询样本，输出 P50/P95/最大值。"""
from __future__ import annotations

import argparse
import sqlite3
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters.text.opencc_normalizer import OpenccNormalizer
from adapters.sqlite.connection import connect
from adapters.sqlite.corpus_repo import SqliteCorpusRepository
from adapters.sqlite.retriever import SqliteRetriever
from adapters.topics.file_index import SqliteTopicIndex
from core.services.presenter import present
from core.services.query_router import plan_query


def samples(conn: sqlite3.Connection) -> list[str]:
    rows = conn.execute(
        "SELECT body FROM passages WHERE expression_id='analects-zh-original' ORDER BY passage_id LIMIT 60"
    ).fetchall()
    items: list[str] = []
    for r in rows:
        body = r["body"]
        if len(body) >= 6:
            items.append(body[3:6])
    items += ["仁是什么", "学而时习之", "人性可改变吗", "为政", "学", "學", "量子纠缠实验验证"]
    return (items * 2)[:100]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default=str(ROOT / "textimonium.db"))
    args = parser.parse_args()
    conn = connect(args.db)
    try:
        corpus = SqliteCorpusRepository(conn)
        retriever = SqliteRetriever(conn)
        topics = SqliteTopicIndex(conn)
        queries = samples(conn)
        durations: list[float] = []
        degraded: list[float] = []
        for q in queries:
            t0 = time.perf_counter()
            plan = plan_query(q, topics, retriever, corpus, normalizer=OpenccNormalizer())
            present(plan, corpus)
            ms = (time.perf_counter() - t0) * 1000
            durations.append(ms)
            if plan.degraded:
                degraded.append(ms)
        durations.sort()
        p50 = statistics.median(durations)
        p95 = durations[int(len(durations) * 0.95) - 1]
        print(f"样本数: {len(durations)} | 短词降级样本: {len(degraded)}")
        print(f"P50: {p50:.2f} ms | P95: {p95:.2f} ms | 最大: {max(durations):.2f} ms")
        if degraded:
            print(f"短词降级 P50: {statistics.median(degraded):.2f} ms | 最大: {max(degraded):.2f} ms")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
