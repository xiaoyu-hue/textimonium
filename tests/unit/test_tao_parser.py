"""《道德經》中文原文与 Legge 英译解析器测试。"""

from pathlib import Path

import pytest

from adapters.parsers.tao import _cn_to_int, parse_en, parse_zh
from core.domain.errors import DomainInvariantError

ROOT = Path(__file__).resolve().parent.parent.parent
ZH = (ROOT / "corpora" / "tao" / "tao_zh_original.txt").read_text(encoding="utf-8")
EN = (ROOT / "corpora" / "tao" / "tao_en_legge.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("raw,expected", [("一", 1), ("十一", 11), ("八十一", 81), ("二十", 20)])
def test_cn_to_int(raw, expected):
    assert _cn_to_int(raw) == expected


def test_zh_parser_81_chapters():
    result = parse_zh(ZH)
    assert [k for k, _ in result.passages] == [str(i) for i in range(1, 82)]
    assert result.passages[0][1].startswith("道可道，非常道。")
    assert result.passages[7][1].startswith("上善若水。")
    assert result.passages[-1][1].startswith("信言不美，美言不信。")


def test_en_parser_81_chapters():
    result = parse_en(EN)
    assert [k for k, _ in result.passages] == [str(i) for i in range(1, 82)]
    assert result.passages[0][1].startswith("The Tao that can be trodden")
    assert result.passages[10][1].startswith("The thirty spokes unite")
    assert result.passages[-1][1].startswith("Sincere words are not fine")


def test_parser_requires_gutenberg_boundaries():
    with pytest.raises(DomainInvariantError):
        parse_zh("无边界标记的文本")
    with pytest.raises(DomainInvariantError):
        parse_en("无边界标记的文本")
