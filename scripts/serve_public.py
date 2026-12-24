#!/usr/bin/env python3
"""公网只读演示入口，由部署平台显式调用。

默认本机入口仍为 `uvicorn apps.api.main:app --host 127.0.0.1 --port 8765`（INV-5）。
本入口关闭维护与缺口接口，且不留存访问者查询；语料仅限已核验的公版文本。
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import uvicorn

from apps.api.main import create_app
from scripts.ingest import main as run_ingest


def main() -> None:
    os.environ["TEXTIMONIUM_PUBLIC_DEMO"] = "1"
    port = int(os.getenv("PORT", "8000"))
    db = Path(os.getenv("TEXTIMONIUM_DB", str(ROOT / "textimonium.db")))
    run_ingest(["--db", str(db)])
    uvicorn.run(create_app(db, public_demo=True), host="0.0.0.0", port=port, log_level="warning")


if __name__ == "__main__":
    main()
