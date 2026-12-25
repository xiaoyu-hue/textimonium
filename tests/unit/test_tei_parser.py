"""FR-012 TEI P5 与 ZIM 条目解析单测。"""

from __future__ import annotations

import pytest

from adapters.parsers.tei import parse_tei, parse_zim_entry

TEI_SAMPLE = """<?xml version="1.0" encoding="utf-8"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0">
  <text><body>
    <div n="1"><p n="1">  道可道，  非常道。  </p><p n="2">名可名，非常名。</p></div>
    <div n="2"><l>上善若水</l></div>
  </body></text>
</TEI>
"""


def test_parse_tei_with_namespace_and_coordinates():
    corpus = parse_tei(TEI_SAMPLE)
    assert corpus.passages == [
        ("1.1", "道可道， 非常道。"),
        ("1.2", "名可名，非常名。"),
        ("2.1", "上善若水"),
    ]
    assert len(corpus.cleanups) == 1
    assert corpus.cleanups[0].startswith("1.1:")
    assert corpus.duplicates == 0


def test_parse_tei_without_namespace_and_duplicate_coordinates():
    xml = "<TEI><text><body><div n='1'><p n='1'>甲</p><p n='1'>乙</p></div></body></text></TEI>"
    corpus = parse_tei(xml)
    assert corpus.passages == [("1.1", "甲")]
    assert corpus.duplicates == 1


@pytest.mark.parametrize("xml", ["<notTei/>", "<TEI/>", "<TEI><text>"])
def test_parse_tei_rejects_invalid_input(xml):
    with pytest.raises(ValueError):
        parse_tei(xml)


def test_parse_zim_entry_splits_blank_lines_and_records_cleanup():
    corpus = parse_zim_entry(" 第一段\t内容 \n\n第二段内容\n")
    assert corpus.passages == [("1", "第一段 内容"), ("2", "第二段内容")]
    assert len(corpus.cleanups) == 2
