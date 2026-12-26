"""全自动词表派生纯函数单测。"""

from __future__ import annotations

from core.services.vocab_auto import derive_auto_entries


def _gap(query: str, count: int = 2) -> list[dict[str, object]]:
    return [{"raw_query": query, "route": "concept", "reason": "NO_VERBATIM_EVIDENCE", "created_at": "2026-12-26 10:00:00"} for _ in range(count)]


def test_derives_only_terms_literally_present_in_authorized_passages():
    passages = [("e1", "子曰：克己復禮為仁。一日克己復禮，天下歸仁焉。")]
    entries = derive_auto_entries(
        _gap("克己复礼是什么") + _gap("量子纠缠实验验证", 3),
        passages,
        existing_aliases=["仁"],
        fold=lambda s: s.replace("复", "復").replace("礼", "禮"),
    )
    assert [e.canonical for e in entries] == ["克己復禮"]
    assert entries[0].origin == "auto"
    assert entries[0].entry_id.startswith("auto-")


def test_existing_alias_and_low_frequency_are_not_derived():
    passages = [("e1", "孝弟也者，其為仁之本與。")]
    entries = derive_auto_entries(
        _gap("孝弟是什么") + _gap("仁者爱人", 1),
        passages,
        existing_aliases=["孝弟"],
        min_gap_count=2,
        min_corpus_hits=2,
    )
    assert entries == []


def test_min_corpus_hits_blocks_single_occurrence():
    passages = [("e1", "孝弟也者")]
    assert derive_auto_entries(_gap("孝弟"), passages, [], min_corpus_hits=2) == []
