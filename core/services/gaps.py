"""缺口聚合、标引待办与 CSV 渲染（纯内核确定性函数，无第三方依赖）。

FR-013：按规范化查询聚合、按次数排序、导出 CSV；仅本机维护者可见。
"""

from __future__ import annotations

import csv
import io
import re
import unicodedata
from collections.abc import Callable, Iterable
from dataclasses import dataclass

_WS = re.compile(r"\s+")
_CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")

CSV_COLUMNS = (
    "normalized_query",
    "count",
    "routes",
    "reasons",
    "first_seen",
    "last_seen",
    "samples",
    "suggestion",
)


def normalize_query(raw: str, fold: Callable[[str], str] | None = None) -> str:
    """规范化查询：NFKC、空白折叠、含汉字时去空格、可选字形折叠、转小写。"""
    text = unicodedata.normalize("NFKC", raw)
    text = _WS.sub(" ", text).strip()
    if _CJK.search(text):
        text = text.replace(" ", "")
    if fold is not None:
        text = fold(text)
    return text.lower()


@dataclass(frozen=True)
class GapSummary:
    normalized_query: str
    count: int
    routes: tuple[str, ...]
    reasons: tuple[str, ...]
    first_seen: str
    last_seen: str
    samples: tuple[str, ...]


def aggregate_gaps(
    records: Iterable[dict[str, object]],
    *,
    fold: Callable[[str], str] | None = None,
    min_count: int = 1,
    limit: int = 100,
    sample_limit: int = 3,
) -> list[GapSummary]:
    """按规范化查询聚合缺口，按次数降序、查询字典序升序稳定排序。"""
    grouped: dict[str, dict[str, object]] = {}
    for record in records:
        raw = str(record.get("raw_query", ""))
        key = normalize_query(raw, fold)
        if not key:
            continue
        entry = grouped.setdefault(
            key,
            {"count": 0, "routes": set(), "reasons": set(), "samples": [], "first": "", "last": ""},
        )
        entry["count"] = int(entry["count"]) + 1
        entry["routes"].add(str(record.get("route", "")))
        entry["reasons"].add(str(record.get("reason", "")))
        samples: list[str] = entry["samples"]  # type: ignore[assignment]
        if raw not in samples and len(samples) < sample_limit:
            samples.append(raw)
        created = str(record.get("created_at", ""))
        if created:
            first = str(entry["first"])
            last = str(entry["last"])
            entry["first"] = min(first, created) if first else created
            entry["last"] = max(last, created) if last else created

    summaries = [
        GapSummary(
            normalized_query=key,
            count=int(entry["count"]),
            routes=tuple(sorted(str(x) for x in entry["routes"] if x)),  # type: ignore[union-attr]
            reasons=tuple(sorted(str(x) for x in entry["reasons"] if x)),  # type: ignore[union-attr]
            first_seen=str(entry["first"]),
            last_seen=str(entry["last"]),
            samples=tuple(entry["samples"]),  # type: ignore[arg-type]
        )
        for key, entry in grouped.items()
        if int(entry["count"]) >= min_count
    ]
    summaries.sort(key=lambda s: (-s.count, s.normalized_query))
    return summaries[:limit]


def covered_by_alias(
    normalized_query: str, aliases: Iterable[str], *, fold: Callable[[str], str] | None = None
) -> bool:
    """判断缺口查询是否已被现有主题别名覆盖。单字别名过宽，仅相等时算覆盖。"""
    query = normalize_query(normalized_query, fold)
    for alias in aliases:
        norm = normalize_query(alias, fold)
        if not norm:
            continue
        if norm == query or (len(norm) >= 2 and norm in query):
            return True
    return False


def suggestion_for(summary: GapSummary, covered: bool) -> str:
    """给出补书或补标引的维护建议，不生成答案。"""
    if covered:
        return "已有别名覆盖：检查召回路径与逐字命中"
    if "DEGRADED_NO_HIT" in summary.reasons and "NO_VERBATIM_EVIDENCE" not in summary.reasons:
        return "短词降级无命中：核对是否属库外主题"
    return "库外缺口：按频次决定是否补入公版原典与主题标引"


def build_topic_todo(
    summaries: Iterable[GapSummary],
    aliases: Iterable[str],
    *,
    fold: Callable[[str], str] | None = None,
) -> list[dict[str, object]]:
    """生成标引待办列表：未被已有别名覆盖的高频缺口。"""
    alias_list = list(aliases)
    todo: list[dict[str, object]] = []
    for summary in summaries:
        covered = covered_by_alias(summary.normalized_query, alias_list, fold=fold)
        if covered:
            continue
        todo.append(
            {
                "normalized_query": summary.normalized_query,
                "count": summary.count,
                "routes": list(summary.routes),
                "reasons": list(summary.reasons),
                "last_seen": summary.last_seen,
                "samples": list(summary.samples),
                "suggestion": suggestion_for(summary, covered=False),
            }
        )
    return todo


def render_gaps_csv(
    summaries: Iterable[GapSummary],
    aliases: Iterable[str] = (),
    *,
    fold: Callable[[str], str] | None = None,
) -> str:
    """按固定列顺序渲染 UTF-8 CSV，供维护者本地存档与表格分析。"""
    alias_list = list(aliases)
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for summary in summaries:
        covered = covered_by_alias(summary.normalized_query, alias_list, fold=fold)
        writer.writerow(
            {
                "normalized_query": summary.normalized_query,
                "count": summary.count,
                "routes": ";".join(summary.routes),
                "reasons": ";".join(summary.reasons),
                "first_seen": summary.first_seen,
                "last_seen": summary.last_seen,
                "samples": ";".join(summary.samples),
                "suggestion": suggestion_for(summary, covered),
            }
        )
    return buffer.getvalue()
