"""全自动词表闭环集成测试：缺口 → 授权正文校验 → 词表 → 检索生效。"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from adapters.sqlite.connection import connect
from adapters.vocabularies.file_vocabulary import FileVocabulary
from scripts.ingest import main as run_ingest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "auto_vocab.py"
CORE_VOCAB = ROOT / "corpora" / "vocabularies" / "core.json"


def test_auto_vocab_cli_derives_literal_terms_and_is_idempotent(tmp_path):
    db = tmp_path / "t.db"
    out = tmp_path / "auto.json"
    run_ingest(["--db", str(db)])
    conn = connect(db)
    try:
        for q in ("孝弟是什么", "孝弟是什么", "量子纠缠实验验证", "量子纠缠实验验证", "量子纠缠实验验证"):
            conn.execute(
                "INSERT INTO gap_records(raw_query, route, reason) VALUES (?,?,?)",
                (q, "concept", "NO_VERBATIM_EVIDENCE"),
            )
        conn.commit()
    finally:
        conn.close()

    cmd = [sys.executable, str(SCRIPT), "--db", str(db), "--output", str(out), "--min-gap-count", "2"]
    first = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, check=True)
    assert "全自动词表已更新" in first.stdout
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["origin"] == "auto"
    assert [e["canonical"] for e in data["entries"]] == ["孝弟"]
    assert data["entries"][0]["origin"] == "auto"

    vocab = FileVocabulary(CORE_VOCAB, (out,))
    assert "孝弟" in vocab.expand("孝弟是什么")
    assert vocab.expand("量子纠缠实验验证") == []

    subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, check=True)
    assert json.loads(out.read_text(encoding="utf-8")) == data
