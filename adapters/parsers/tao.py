"""《道德經》中文原文（Gutenberg #7337）与 Legge 英译（Gutenberg #216）切段解析。

按 81 章对齐；逻辑坐标统一为章号 "1" 至 "81"。
中文版以「第X章」独行分段；英译版以章号行分段，含少量「章号单独成行」的排版。
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from core.domain.errors import DomainInvariantError

_DIGITS = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
           "六": 6, "七": 7, "八": 8, "九": 9}
_UNITS = {"十": 10, "百": 100}
_ZH_CHAPTER = re.compile(r"^第([一二三四五六七八九十百零]+)章\s*$")
# Legge 译本（Gutenberg #216）每章之间以两个空行分隔，章内段号前仅一个空行。
# 因此「>=2 个前导空行 + 行首章号」可无歧义区分章号与段号。
_EN_CHAPTER = re.compile(r"^\s*(?:Ch\.\s*)?(\d{1,2})\.\s*(?:1\.\s*)?")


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


def _join_zh_lines(lines: list[str]) -> str:
    return "".join(line.strip() for line in lines if line.strip())


def _join_en_lines(lines: list[str]) -> str:
    """英文按空白折行合并，诗歌行保留为单空格连接。"""
    return " ".join(line.strip() for line in lines if line.strip())


def parse_zh(text: str) -> ParsedText:
    lines = _body_between(text).splitlines()
    starts: list[tuple[int, int]] = []
    for idx, line in enumerate(lines):
        m = _ZH_CHAPTER.match(line.strip())
        if m:
            starts.append((_cn_to_int(m.group(1)), idx))
    if [n for n, _ in starts] != list(range(1, 82)):
        raise DomainInvariantError("中文《道德經》章节序列不完整")
    passages: list[tuple[str, str]] = []
    for pos, (chapter, idx) in enumerate(starts):
        stop = starts[pos + 1][1] if pos + 1 < len(starts) else len(lines)
        body = _join_zh_lines(lines[idx + 1 : stop])
        if not body:
            raise DomainInvariantError(f"中文第 {chapter} 章正文为空")
        passages.append((str(chapter), body))
    return ParsedText(passages)


def parse_en(text: str) -> ParsedText:
    lines = _body_between(text).splitlines()
    starts: list[tuple[int, int]] = []
    for idx, line in enumerate(lines):
        m = _EN_CHAPTER.match(line)
        if m is None:
            continue
        blanks = 0
        while idx - 1 - blanks >= 0 and not lines[idx - 1 - blanks].strip():
            blanks += 1
        if blanks >= 2:
            starts.append((int(m.group(1)), idx))
    if [chapter for chapter, _ in starts] != list(range(1, 82)):
        raise DomainInvariantError("英译《道德經》章节序列不完整或错序")
    starts = [(idx, chapter) for chapter, idx in starts]
    passages: list[tuple[str, str]] = []
    for pos, (idx, chapter) in enumerate(starts):
        stop = starts[pos + 1][0] if pos + 1 < len(starts) else len(lines)
        chunk = lines[idx : stop]
        chunk[0] = re.sub(r"^\s*(?:Ch\.\s*)?\d{1,2}\.\s*(?:1\.\s*)?", "", chunk[0])
        body = _join_en_lines(chunk)
        if not body:
            raise DomainInvariantError(f"英译第 {chapter} 章正文为空")
        passages.append((str(chapter), body))
    return ParsedText(passages)
