"""FR-013 缺口聚合、标引待办与 CSV 的确定性单测。"""

from __future__ import annotations

import csv
import io

from core.services.gaps import (
    CSV_COLUMNS,
    aggregate_gaps,
    build_topic_todo,
    covered_by_alias,
    normalize_query,
    render_gaps_csv,
)


_S2T = str.maketrans(
    "学时而习纠缠实验验证库内命题么",
    "學時而習糾纏實驗驗證庫內命題麼",
)


def _record(query: str, *, route: str = "concept", reason: str = "NO_VERBATIM_EVIDENCE", at: str = "2026-12-24 10:00:00"):
    return {"raw_query": query, "route": route, "reason": reason, "created_at": at}


def test_normalize_query_fold_whitespace_and_nfkc():
    assert normalize_query(" 仁　 是什么 ") == "仁是什么"
    assert normalize_query("What Is Ren") == "what is ren"
    assert normalize_query("学而时习之", fold=lambda s: s.translate(_S2T)) == "學而時習之"
    assert normalize_query("   ") == ""


def test_aggregate_groups_by_normalized_query_and_sorts_by_count():
    records = [
        _record("量子纠缠实验验证", at="2026-12-24 10:00:00"),
        _record("量子 纠缠实验验证", route="fragment", at="2026-12-24 11:00:00"),
        _record("量子糾纏實驗驗證", at="2026-12-24 12:00:00"),
        _record("仁是什么", at="2026-12-24 09:00:00"),
    ]
    items = aggregate_gaps(records, fold=lambda s: s.translate(_S2T))
    assert len(items) == 2
    assert items[0].normalized_query == "量子糾纏實驗驗證"
    assert items[0].count == 3
    assert items[0].routes == ("concept", "fragment")
    assert items[0].first_seen == "2026-12-24 10:00:00"
    assert items[0].last_seen == "2026-12-24 12:00:00"
    assert items[0].samples == ("量子纠缠实验验证", "量子 纠缠实验验证", "量子糾纏實驗驗證")
    assert items[1].normalized_query == "仁是什麼"


def test_aggregate_respects_min_count_and_limit():
    records = [_record("问一"), _record("问一"), _record("问二"), _record("问三")]
    items = aggregate_gaps(records, min_count=2)
    assert [s.normalized_query for s in items] == ["问一"]
    limited = aggregate_gaps(records, limit=2)
    assert len(limited) == 2


def test_alias_coverage_and_topic_todo():
    items = aggregate_gaps([_record("仁是什么"), _record("量子纠缠实验验证"), _record("未知命题")])
    assert covered_by_alias("仁是什么的人", ["仁是什么"])
    assert not covered_by_alias("仁是什么的人", ["仁"])
    assert not covered_by_alias("量子纠缠实验验证", ["仁是什么", "无为"])
    todo = build_topic_todo(items, ["仁是什么", "无为"])
    assert [r["normalized_query"] for r in todo] == ["未知命题", "量子纠缠实验验证"]
    assert all(r["suggestion"] for r in todo)


def test_render_gaps_csv_has_stable_columns_and_escapes_semicolons():
    items = aggregate_gaps(
        [
            _record("仁是什么", route="concept", reason="NO_VERBATIM_EVIDENCE"),
            _record("仁是什么", route="fragment", reason="DEGRADED_NO_HIT"),
        ]
    )
    text = render_gaps_csv(items, ["仁是什么"])
    rows = list(csv.DictReader(io.StringIO(text)))
    assert tuple(rows[0]) == CSV_COLUMNS
    assert rows[0]["normalized_query"] == "仁是什么"
    assert rows[0]["count"] == "2"
    assert rows[0]["routes"] == "concept;fragment"
    assert rows[0]["suggestion"] == "已有别名覆盖：检查召回路径与逐字命中"


def test_empty_records_render_header_only():
    assert render_gaps_csv([]).strip() == ",".join(CSV_COLUMNS)
