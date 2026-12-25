"""TEI P5 与 ZIM 条目文本解析器（FR-012）。

TEI 解析仅使用标准库 ElementTree；逐段清洗动作留痕，供导入审计表记录。
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

TEI_NS = "http://www.tei-c.org/ns/1.0"
_WS = re.compile(r"\s+")
_PARA_TAGS = {"p", "l", "ab"}


@dataclass(frozen=True)
class TeiCorpus:
    passages: list[tuple[str, str]]
    cleanups: tuple[str, ...] = field(default_factory=tuple)
    duplicates: int = 0


def _local(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def _clean(raw: str) -> tuple[str, bool]:
    text = _WS.sub(" ", raw).strip()
    return text, text != raw


def parse_tei(xml_text: str) -> TeiCorpus:
    """解析 TEI P5 的 text/body 段落，用 div/@n 与段序号构造稳定逻辑坐标。"""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError(f"TEI XML 解析失败：{exc}") from exc
    if _local(root.tag) != "TEI":
        raise ValueError("根元素不是 TEI")

    body = next(
        (node for node in root.iter() if _local(node.tag) == "body"),
        None,
    )
    if body is None:
        raise ValueError("TEI 缺少 text/body")

    passages: list[tuple[str, str]] = []
    cleanups: list[str] = []
    seen: set[str] = set()
    duplicates = 0

    def walk(node: ET.Element, prefix: str) -> None:
        nonlocal duplicates
        counter = 0
        for child in node:
            name = _local(child.tag)
            if name == "div":
                div_n = child.get("n") or ""
                next_prefix = f"{prefix}.{div_n}" if prefix and div_n else (div_n or prefix)
                walk(child, next_prefix)
            elif name in _PARA_TAGS:
                text, changed = _clean("".join(child.itertext()))
                if not text:
                    continue
                counter += 1
                n = child.get("n")
                if n and prefix:
                    logical = f"{prefix}.{n}"
                elif n:
                    logical = n
                elif prefix:
                    logical = f"{prefix}.{counter}"
                else:
                    logical = str(counter)
                if logical in seen:
                    duplicates += 1
                    continue
                seen.add(logical)
                if changed:
                    cleanups.append(f"{logical}: 合并空白并去首尾")
                passages.append((logical, text))

    walk(body, "")
    return TeiCorpus(passages=passages, cleanups=tuple(cleanups), duplicates=duplicates)


def parse_zim_entry(text: str) -> TeiCorpus:
    """解析从 ZIM 导出的条目纯文本：以空行分段，坐标按段序 1..N。"""
    passages: list[tuple[str, str]] = []
    cleanups: list[str] = []
    seen: set[str] = set()
    duplicates = 0
    for idx, block in enumerate(re.split(r"\n\s*\n", text), start=1):
        body, changed = _clean(block)
        if not body:
            continue
        logical = str(idx)
        if logical in seen:
            duplicates += 1
            continue
        seen.add(logical)
        if changed:
            cleanups.append(f"{logical}: 合并空白并去首尾")
        passages.append((logical, body))
    return TeiCorpus(passages=passages, cleanups=tuple(cleanups), duplicates=duplicates)
