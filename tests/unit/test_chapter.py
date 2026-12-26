"""章节层级与上下文边界单测。"""

from core.services.chapter import parent_scope, sibling_window


def test_parent_scope():
    assert parent_scope("1") is None
    assert parent_scope("1.2") == "1"
    assert parent_scope("3.2.1") == "3.2"


def test_sibling_window_stays_in_same_chapter():
    logicals = ["1.1", "1.2", "2.1", "2.2", "3.1"]
    assert sibling_window(logicals, "2.1", radius=1) == ["2.1", "2.2"]
    assert sibling_window(logicals, "1.2", radius=1) == ["1.1", "1.2"]


def test_sibling_window_keeps_flat_order_for_single_level():
    logicals = ["1", "2", "3"]
    assert sibling_window(logicals, "2", radius=1) == ["1", "2", "3"]


def test_sibling_window_edge_cases():
    assert sibling_window(["1.1"], "9.9") == []
    assert sibling_window(["1.1", "1.2"], "1.1", radius=-1) == []
