"""本维护者缺口回看命令行：FR-013 高频缺口、标引待办、导入审计与 CSV 导出。

仅读取本机 SQLite 数据库，不访问网络，不进入公网演示模式。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from adapters.sqlite.connection import connect, init_db  # noqa: E402
from adapters.sqlite.corpus_repo import SqliteCorpusRepository
from adapters.text.opencc_normalizer import OpenccNormalizer
from core.services.gaps import (
    aggregate_gaps,
    build_topic_todo,
    covered_by_alias,
    render_gaps_csv,
    suggestion_for,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="文证本机缺口回看（FR-013）")
    parser.add_argument("--db", type=Path, default=ROOT / "textimonium.db", help="本机 SQLite 数据库路径")
    parser.add_argument("--min-count", type=int, default=1, help="只显示出现次数不少于该值的缺口")
    parser.add_argument("--limit", type=int, default=100, help="最多显示的聚合条数")
    parser.add_argument("--sort", choices=("count", "recent"), default="count", help="排序方式")
    parser.add_argument("--csv", action="store_true", help="以 CSV 格式输出高频缺口")
    parser.add_argument("--output", type=Path, help="将 CSV 写入指定文件（需配合 --csv）")
    parser.add_argument("--todo", action="store_true", help="仅输出标引待办列表")
    parser.add_argument("--audits", action="store_true", help="追加输出导入审计记录")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    conn = connect(args.db)
    try:
        init_db(conn)
        repo = SqliteCorpusRepository(conn)
        fold = OpenccNormalizer().to_traditional
        records = repo.list_all_gaps()
        aliases = repo.list_topic_aliases()
        items = aggregate_gaps(records, fold=fold, min_count=args.min_count, limit=args.limit)
        if args.sort == "recent":
            items = sorted(items, key=lambda s: (s.last_seen, s.count), reverse=True)

        if args.csv:
            content = render_gaps_csv(items, aliases, fold=fold)
            if args.output:
                args.output.write_text(content, encoding="utf-8")
                print(f"已导出 {len(items)} 条缺口聚合到 {args.output}")
            else:
                sys.stdout.write(content)
            return 0

        if args.todo:
            todo = build_topic_todo(items, aliases, fold=fold)
            if not todo:
                print("标引待办：无")
            for row in todo:
                print(f"[{row['count']:>3} 次] {row['normalized_query']} — {row['suggestion']}")
            return 0

        print(f"缺口记录 {len(records)} 条，聚合 {len(items)} 条，按{args.sort}排序")
        for summary in items:
            covered = covered_by_alias(summary.normalized_query, aliases, fold=fold)
            print(
                f"[{summary.count:>3} 次] {summary.normalized_query} "
                f"| 路径={','.join(summary.routes) or '-'} "
                f"| 原因={','.join(summary.reasons) or '-'} "
                f"| 末次={summary.last_seen or '-'} "
                f"| 建议={suggestion_for(summary, covered)}"
            )
        if args.audits:
            print("\n导入审计记录（最近 20 条）：")
            for audit in repo.list_ingest_audits(limit=20):
                print(
                    f"  {audit['created_at']} {audit['batch_id']} "
                    f"{audit['step']}/{audit['action']} {audit['input_hash'][:12]}"
                )
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
