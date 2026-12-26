"""《孟子》中文原本解析器单测。"""

from pathlib import Path

import pytest

from adapters.parsers.mencius import parse_zh
from core.domain.errors import DomainInvariantError

ROOT = Path(__file__).resolve().parent.parent.parent
SOURCE = ROOT / "corpora" / "mencius" / "mencius_zh_original.txt"


def test_parse_real_mencius_structure_and_anchor_quotes():
    parsed = parse_zh(SOURCE.read_text(encoding="utf-8"))
    refs = [ref for ref, _ in parsed.passages]
    assert len(parsed.passages) == 260
    assert refs[0] == "1.1"
    assert refs[-1] == "14.38"
    assert len(set(refs)) == len(refs)
    body = dict(parsed.passages)
    assert "亦有仁義而已矣" in body["1.1"]
    assert "浩然之氣" in body["3.2"]
    assert "得道者多助" in body["4.1"]
    assert "孟子道性善" in body["5.1"]
    assert "富貴不能淫" in body["6.2"]
    assert "民為貴，社稷次之，君為輕" in body["14.14"]
    assert body["8.10"] == "孟子曰：「仲尼不為已甚者。」"


def test_parse_rejects_missing_gutenberg_boundary():
    with pytest.raises(DomainInvariantError, match="正文边界"):
        parse_zh("卷之一梁惠王上\n　　一\n　　孟子見梁惠王。")


def test_parse_rejects_wrong_volume_order():
    text = (
        "*** START OF THE PROJECT GUTENBERG EBOOK 孟子 ***\n"
        "卷之二公孫丑上\n　　一\n　　孟子曰。\n"
        "*** END OF THE PROJECT GUTENBERG EBOOK 孟子 ***\n"
    )
    with pytest.raises(DomainInvariantError, match="卷序"):
        parse_zh(text)
