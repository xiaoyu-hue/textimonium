"""CTS URN 解析与生成。

语法：urn:cts:{namespace}:{textgroup}.{work}.{version}:{p1}.{p2}[@{start}-{end}]
字符级子引用仅在包含 version 时合法，与 CTS URN 规范一致。
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from core.domain.errors import InvalidUrnError

_URN_RE = re.compile(
    r"^urn:cts:([A-Za-z0-9_-]+):"
    r"([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+):"
    r"([A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*)"
    r"(?:@(\d+)-(\d+))?$"
)


@dataclass(frozen=True)
class CtsUrn:
    namespace: str
    textgroup: str
    work: str
    version: str
    passage_nodes: tuple[str, ...]
    char_start: int | None = None
    char_end: int | None = None

    @property
    def logical_passage(self) -> str:
        return ".".join(self.passage_nodes)

    def base(self) -> str:
        return (
            f"urn:cts:{self.namespace}:"
            f"{self.textgroup}.{self.work}.{self.version}:{self.logical_passage}"
        )

    def __str__(self) -> str:
        base = self.base()
        if self.char_start is None or self.char_end is None:
            return base
        return f"{base}@{self.char_start}-{self.char_end}"


def parse_urn(raw: str) -> CtsUrn:
    """解析严格格式的 CTS URN，非法时抛 InvalidUrnError。"""
    if not isinstance(raw, str) or not raw.strip():
        raise InvalidUrnError("空坐标")
    match = _URN_RE.match(raw.strip())
    if match is None:
        raise InvalidUrnError(raw)
    ns, tg, work, version, passage, start, end = match.groups()
    start_i = int(start) if start is not None else None
    end_i = int(end) if end is not None else None
    if (start_i is None) != (end_i is None):
        raise InvalidUrnError("字符偏移必须成对出现")
    if start_i is not None and end_i is not None and end_i <= start_i:
        raise InvalidUrnError("结束偏移必须大于起始偏移")
    return CtsUrn(ns, tg, work, version, tuple(passage.split(".")), start_i, end_i)


_TARGET_REF_RE = re.compile(
    r"^([A-Za-z0-9_-]+):([A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*)$"
)


def parse_target_ref(raw: str) -> tuple[str, str]:
    """解析主题坐标的 `expression_id:logical_passage` 引用，非法时抛 InvalidUrnError。"""
    if not isinstance(raw, str):
        raise InvalidUrnError("主题坐标引用必须为字符串")
    match = _TARGET_REF_RE.fullmatch(raw.strip())
    if match is None:
        raise InvalidUrnError(f"主题坐标引用格式非法：{raw}")
    return match.group(1), match.group(2)


def build_urn(
    namespace: str,
    textgroup: str,
    work: str,
    version: str,
    logical_passage: str,
    char_start: int | None = None,
    char_end: int | None = None,
) -> CtsUrn:
    """由结构化字段构造 CtsUrn 并校验结果。"""
    nodes = tuple(logical_passage.split("."))
    if not all(nodes):
        raise InvalidUrnError("逻辑坐标不能为空")
    urn = CtsUrn(namespace, textgroup, work, version, nodes, char_start, char_end)
    return parse_urn(str(urn))
