#!/usr/bin/env python3
"""导入单份 TEI P5、ZIM 条目或纯文本（FR-012）。

用法：python scripts/ingest_document.py --tei 书.xml --expression-id my-zh-original
授权凭证须先登记于 corpora/LICENSES.csv；缺记录时整批拒绝并回滚。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from adapters.parsers.tei import TeiCorpus, parse_tei, parse_zim_entry  # noqa: E402
from adapters.sqlite.connection import connect, init_db  # noqa: E402
from adapters.sqlite.corpus_repo import SqliteCorpusRepository  # noqa: E402
from core.domain.models import WorkUrn  # noqa: E402
from core.services.ingestion import IngestBatch, ingest  # noqa: E402
from scripts.ingest import load_licenses  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="导入单份已授权 TEI / ZIM 条目 / 纯文本")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--tei", type=Path, help="TEI P5 XML 文件路径")
    group.add_argument("--zim-entry", type=Path, help="ZIM 条目纯文本文件路径")
    group.add_argument("--text", type=Path, help="普通纯文本文件路径（按空行分段）")
    parser.add_argument("--expression-id", required=True, help="授权台账中的 expression_id")
    parser.add_argument("--work-id", help="作品标识，默认与 expression-id 相同")
    parser.add_argument("--author", default="Unknown", help="作者名")
    parser.add_argument("--db", type=Path, default=ROOT / "textimonium.db", help="本机 SQLite 路径")
    parser.add_argument("--batch-id", help="导入批次标识，默认按文件与表达生成")
    parser.add_argument("--licenses", type=Path, default=ROOT / "corpora" / "LICENSES.csv")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    source = args.tei or args.zim_entry or args.text
    assert source is not None
    raw = source.read_text(encoding="utf-8")
    parsed: TeiCorpus = (
        parse_tei(raw) if args.tei else parse_zim_entry(raw)
    )
    licenses = load_licenses(args.licenses)
    row = licenses.get(args.expression_id)
    if row is None:
        raise SystemExit(f"授权台账缺少 {args.expression_id}，拒绝入库")

    work_id = args.work_id or args.expression_id
    batch_id = args.batch_id or f"document-{args.expression_id}"
    batch = IngestBatch(
        batch_id=batch_id,
        work_id=work_id,
        author=args.author,
        lcc_class=None,
        licenses={args.expression_id: row},
        passages={args.expression_id: parsed.passages},
        work_urn=WorkUrn("textimonium", "tei", work_id.replace("-", "_")),
    )
    conn = connect(args.db)
    repo = SqliteCorpusRepository(conn)
    try:
        init_db(conn)
        with conn:
            stats = ingest(batch, repo)
            detail = f"清洗 {len(parsed.cleanups)} 处；重复坐标 {parsed.duplicates} 处"
            conn.execute(
                "INSERT INTO ingest_audits(batch_id, step, input_hash, action, detail) "
                "VALUES (?,?,?,?,?)",
                (batch_id, "清洗留痕", batch.compute_hash(), "cleanup", detail[:500]),
            )
        print(f"导入完成：{stats}；{detail}")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
