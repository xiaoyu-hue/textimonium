"""启动本机 stdio 只读 MCP 证据服务（默认关闭，需显式调用）。

在 MCP 客户端配置中以此脚本为 stdio 命令；不监听端口、不联网。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apps.mcp.server import serve  # noqa: E402

DEFAULT_DB = ROOT / "textimonium.db"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="文证本机 stdio 只读 MCP 证据服务")
    parser.add_argument("--db", default=str(DEFAULT_DB), help="SQLite 语料库路径")
    args = parser.parse_args(argv)
    db = Path(args.db)
    if not db.exists():
        print(f"语料库不存在：{db}；请先运行 python scripts/ingest.py", file=sys.stderr)
        return 2
    serve(db)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
