#!/usr/bin/env python3
"""全自动缺口→词表闭环：从高频缺口派生已授权正文逐字命中过的检索候选词。

用法：python scripts/auto_vocab.py [--db path] [--min-gap-count 2] [--dry-run]
零人工、零模型、零外联；产物 corpora/vocabularies/auto.json 可整文件删除。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from adapters.sqlite.connection import connect, init_db  # noqa: E402
from adapters.sqlite.corpus_repo import SqliteCorpusRepository  # noqa: E402
from adapters.text.opencc_normalizer import OpenccNormalizer  # noqa: E402
from core.services.vocab_auto import derive_auto_entries  # noqa: E402
from core.services.vocabulary import ControlledEntry  # noqa: E402

VOCAB_DIR = ROOT / "corpora" / "vocabularies"
AUTO_PATH = VOCAB_DIR / "auto.json"


def _load_entries(path: Path) -> list[ControlledEntry]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [
        ControlledEntry(
            entry_id=item["entry_id"],
            canonical=item["canonical"],
            aliases=tuple(item.get("aliases", ())),
            broader=tuple(item.get("broader", ())),
            work_ids=tuple(item.get("work_ids", ())),
            review_status=item.get("review_status", "approved"),
            origin=item.get("origin", "manual"),
        )
        for item in data["entries"]
    ]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="全自动派生受控词表候选词")
    parser.add_argument("--db", type=Path, default=ROOT / "textimonium.db")
    parser.add_argument("--min-gap-count", type=int, default=2, help="缺口至少出现次数")
    parser.add_argument("--min-corpus-hits", type=int, default=2, help="候选词在授权正文至少出现次数")
    parser.add_argument("--max-entries", type=int, default=30)
    parser.add_argument("--output", type=Path, default=AUTO_PATH, help="输出词表路径")
    parser.add_argument("--dry-run", action="store_true", help="只打印派生结果，不写文件")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    conn = connect(args.db)
    try:
        init_db(conn)
        repo = SqliteCorpusRepository(conn)
        fold = OpenccNormalizer().to_traditional
        gaps = repo.list_all_gaps()
        allowed = {"public_domain", "open_license"}
        passages = [
            (row["expression_id"], row["body"])
            for row in conn.execute(
                "SELECT p.expression_id, p.body FROM passages p "
                "JOIN expressions e ON e.expression_id = p.expression_id "
                "WHERE e.license_status IN ('public_domain','open_license')"
            ).fetchall()
        ]
        manual = _load_entries(VOCAB_DIR / "core.json")
        # 每次全量重算自动词表，因此只排除人工词表与已审核主题别名，不排除上次自动产物
        aliases = [term for entry in manual for term in (entry.canonical, *entry.aliases)]
        aliases.extend(repo.list_topic_aliases())
        entries = derive_auto_entries(
            gaps,
            passages,
            aliases,
            fold=fold,
            min_gap_count=args.min_gap_count,
            min_corpus_hits=args.min_corpus_hits,
            max_entries=args.max_entries,
        )
        payload = {
            "version": "1",
            "origin": "auto",
            "policy": "由 scripts/auto_vocab.py 从高频缺口全自动派生；仅收录已授权正文逐字出现过的检索候选词，非证据、非主题坐标",
            "entries": [
                {
                    "entry_id": e.entry_id,
                    "canonical": e.canonical,
                    "aliases": list(e.aliases),
                    "broader": list(e.broader),
                    "work_ids": list(e.work_ids),
                    "review_status": e.review_status,
                    "origin": e.origin,
                }
                for e in entries
            ],
        }
        if args.dry_run:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"全自动词表已更新：{len(entries)} 条（缺口记录 {len(gaps)} 条，授权段落 {len(passages)} 段）")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
