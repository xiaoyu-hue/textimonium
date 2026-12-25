"""V0.2 方案 B 受控词表纯函数单测。"""

from __future__ import annotations

from adapters.vocabularies.file_vocabulary import FileVocabulary
from core.services.vocabulary import (
    ControlledEntry,
    expand_query,
    normalize_term,
    strip_question_suffix,
)
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VOCAB = FileVocabulary(ROOT / "corpora" / "vocabularies" / "core.json")


def test_strip_question_suffix_only_once():
    assert strip_question_suffix("仁爱是什么") == "仁爱"
    assert strip_question_suffix("无为而治的意思") == "无为而治"
    assert strip_question_suffix("仁是什么是什么") == "仁是什么"
    assert strip_question_suffix("仁") == "仁"


def test_expand_exact_question_and_traditional_fold():
    assert "仁" in VOCAB.expand("仁爱是什么")
    assert "無為" in VOCAB.expand("无为而治的意思")
    assert "學" in VOCAB.expand("学习的方法")
    assert VOCAB.expand("量子纠缠实验验证") == []


def test_expand_rejects_partial_substring_near_miss():
    """篡改句不得由子串推断扩展到正确原句（AC-07）。"""
    assert VOCAB.expand("學而時習知") == []
    assert VOCAB.expand("仁愛不愛") == []


def test_draft_entry_is_ignored_and_limit_respected():
    entries = [
        ControlledEntry("e1", "道", ("大道",), review_status="draft"),
        ControlledEntry("e2", "仁", ("仁愛", "仁德", "仁者"), review_status="approved"),
    ]
    assert expand_query("道", entries) == []
    assert len(expand_query("仁", entries, limit=2)) <= 2
    assert normalize_term(" 仁　愛 ") == "仁愛"
