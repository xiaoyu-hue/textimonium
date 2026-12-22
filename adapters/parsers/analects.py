"""《論語》中文原文与 Legge 英译的结构化解析。

两份公版文本均按 20 卷与卷内章次编排，可共用 卷.章 逻辑坐标。
"""

from __future__ import annotations

import re
from dataclasses import dataclass

CHAPTER_ZH = re.compile(r"^(\d+)\.\s*(.+)$")
BOOK_ZH = re.compile(r"^[^\d\s]{2,6}第[一二三四五六七八九十]+$")
BOOK_EN = re.compile(r"^\s*BOOK\s+([IVX]+)\.\s")
CHAP_EN = re.compile(r"^\s*(?:CHAPTER|CHAP\.)\s+([IVX]+)\.\s")


@dataclass(frozen=True)
class ParsedCorpus:
    passages: list[tuple[str, str]]
    duplicates: int = 0


def _roman_to_int(value: str) -> int:
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    prev = 0
    for ch in reversed(value.upper()):
        n = values[ch]
        total += n if n >= prev else -n
        prev = n
    return total


def _body(text: str) -> list[str]:
    start = text.find("*** START OF THE PROJECT GUTENBERG EBOOK")
    end = text.find("*** END OF THE PROJECT GUTENBERG EBOOK")
    if start < 0 or end < 0:
        raise ValueError("缺少古腾堡 START/END 标记")
    first_nl = text.find("\n", start)
    return text[first_nl + 1 : end].splitlines()


def parse_zh(text: str) -> ParsedCorpus:
    """解析中文原文，输出 (卷.章, 原始字面正文)。"""
    book = 0
    items: list[tuple[str, str]] = []
    seen: set[str] = set()
    duplicates = 0
    for raw in _body(text):
        line = raw.strip()
        if not line:
            continue
        if BOOK_ZH.match(line):
            book += 1
            continue
        if book == 0:
            continue
        m = CHAPTER_ZH.match(line)
        if m is None:
            continue
        logical = f"{book}.{int(m.group(1))}"
        body = m.group(2).strip()
        if logical in seen:
            duplicates += 1
            continue
        seen.add(logical)
        items.append((logical, body))
    return ParsedCorpus(items, duplicates)


def parse_en(text: str) -> ParsedCorpus:
    """解析 Legge 英译，输出 (卷.章, 原始字面正文)。"""
    book = 0
    chapter: str | None = None
    buffer: list[str] = []
    items: list[tuple[str, str]] = []
    seen: set[str] = set()
    duplicates = 0
    lines = _body(text)

    def flush() -> None:
        nonlocal chapter, buffer, duplicates
        if chapter is None or not buffer:
            buffer = []
            return
        if chapter in seen:
            duplicates += 1
            buffer = []
            return
        seen.add(chapter)
        body = " ".join(" ".join(buffer).split())
        items.append((chapter, body))
        buffer = []

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        bm = BOOK_EN.match(raw)
        if bm:
            flush()
            chapter = None
            book = _roman_to_int(bm.group(1))
            continue
        cm = CHAP_EN.match(raw)
        if cm and book > 0:
            flush()
            chapter = f"{book}.{_roman_to_int(cm.group(1))}"
            tail = raw[cm.end() :].strip()
            if tail:
                buffer.append(tail)
            continue
        if chapter is not None:
            buffer.append(line)
    flush()
    return ParsedCorpus(items, duplicates)
