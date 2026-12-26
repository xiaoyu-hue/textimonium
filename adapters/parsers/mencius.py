"""《孟子》中文原本（Gutenberg #24178）切段解析。

按「卷-章」两级坐标切分，逻辑坐标统一为 "1.1" 至 "14.38"（卷号.章号）。
中文正文按行折行排版，行首全角缩进用于标示章号与段落，拼接时去掉缩进与空白。
本版仅含中文原本，无英译对勘；不虚构对照表达。
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from core.domain.errors import DomainInvariantError

_DIGITS = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
           "六": 6, "七": 7, "八": 8, "九": 9}
_UNITS = {"十": 10, "百": 100}
_VOLUME = re.compile(r"^卷之([一二三四五六七八九十]+)(梁惠王[上下]|公孫丑[上下]|滕文公[上下]|離婁[上下]|萬章[上下]|告子[上下]|盡心[上下])\s*$")
_CHAPTER = re.compile(r"^[\u3000]*([一二三四五六七八九十百]+)(?:[\u3000]{2,}(.+))?\s*$")
_VOLUMES = (
    ("一", "梁惠王上"), ("一", "梁惠王下"),
    ("二", "公孫丑上"), ("二", "公孫丑下"),
    ("三", "滕文公上"), ("三", "滕文公下"),
    ("四", "離婁上"), ("四", "離婁下"),
    ("五", "萬章上"), ("五", "萬章下"),
    ("六", "告子上"), ("六", "告子下"),
    ("七", "盡心上"), ("七", "盡心下"),
)
_EXPECTED_TOTAL = 260


@dataclass(frozen=True)
class ParsedText:
    passages: list[tuple[str, str]]


def _cn_to_int(raw: str) -> int:
    total = 0
    current = 0
    for ch in raw:
        if ch in _DIGITS:
            current = _DIGITS[ch]
        elif ch in _UNITS:
            unit = _UNITS[ch]
            total += (current or 1) * unit
            current = 0
        else:
            raise DomainInvariantError(f"无法解析中文数字：{raw}")
    return total + current


def _body_between(text: str) -> str:
    start = text.find("*** START OF THE PROJECT GUTENBERG EBOOK")
    end = text.find("*** END OF THE PROJECT GUTENBERG EBOOK")
    if start < 0 or end <= start:
        raise DomainInvariantError("缺少 Project Gutenberg 正文边界标记")
    return text[start:end]


def parse_zh(text: str) -> ParsedText:
    """解析 Gutenberg #24178《孟子》文本，返回按卷章排序的段落列表。"""
    passages: list[tuple[str, str]] = []
    volume = 0
    chapter = 0
    buf: list[str] = []
    chapter_counts: dict[int, int] = {}

    def flush() -> None:
        nonlocal buf
        body = "".join(buf)
        if body:
            passages.append((f"{volume}.{chapter}", body))
            chapter_counts[volume] = chapter_counts.get(volume, 0) + 1
        buf = []

    for raw in _body_between(text).splitlines():
        line = raw.strip()
        if not line:
            continue
        vol = _VOLUME.match(line)
        if vol:
            flush()
            expected = _VOLUMES[volume] if volume < len(_VOLUMES) else None
            if expected != (vol.group(1), vol.group(2)):
                raise DomainInvariantError(f"《孟子》卷序或名称异常：{line}")
            volume += 1
            chapter = 0
            continue
        chap = _CHAPTER.match(raw)
        if chap and volume > 0:
            flush()
            new_chapter = _cn_to_int(chap.group(1))
            if new_chapter != chapter + 1:
                raise DomainInvariantError(f"《孟子》卷 {volume} 章序不连续：{chapter} -> {new_chapter}")
            chapter = new_chapter
            if chap.group(2):
                buf.append(chap.group(2).strip())
            continue
        if volume > 0 and chapter > 0:
            buf.append(line)

    flush()
    if volume != 14 or len(passages) != _EXPECTED_TOTAL:
        raise DomainInvariantError(
            f"《孟子》卷章数量异常：卷 {volume}，共 {len(passages)} 章（预期 14 卷 260 章）"
        )
    for v in range(1, 15):
        if chapter_counts.get(v, 0) < 1:
            raise DomainInvariantError(f"《孟子》卷 {v} 无正文")
    return ParsedText(passages)
