import pytest

from core.domain.errors import InvalidUrnError
from core.domain.urn import build_urn, parse_target_ref, parse_urn


def test_parse_full_urn():
    urn = parse_urn("urn:cts:textimonium:analects.confucian_analects.analects-zh-original:1.2.3@1240-1288")
    assert urn.logical_passage == "1.2.3"
    assert urn.char_start == 1240
    assert urn.char_end == 1288
    assert str(urn).endswith("@1240-1288")


def test_parse_base_urn():
    urn = parse_urn("urn:cts:textimonium:analects.confucian_analects.analects-zh-original:1.1")
    assert urn.char_start is None
    assert urn.base() == str(urn)


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "urn:cts:textimonium:analects.confucian_analects:1.1",
        "urn:cts:textimonium:analects.confucian_analects.analects-zh-original:1.1@10",
        "urn:cts:textimonium:analects.confucian_analects.analects-zh-original:1.1@20-10",
        "urn:cts:textimonium:analects.confucian_analects.analects-zh-original:",
    ],
)
def test_invalid_urn(raw):
    with pytest.raises(InvalidUrnError):
        parse_urn(raw)


def test_build_urn_roundtrip():
    urn = build_urn("textimonium", "analects", "confucian_analects", "analects-zh-original", "2.3", 5, 20)
    assert parse_urn(str(urn)) == urn


def test_parse_target_ref_valid():
    assert parse_target_ref("analects-zh-original:1.2.3") == ("analects-zh-original", "1.2.3")


@pytest.mark.parametrize("raw", ["", "1.1", "a:", ":1.1", "a:b:c", "a:1..2", "a:1.1@0-3"])
def test_parse_target_ref_invalid(raw):
    with pytest.raises(InvalidUrnError):
        parse_target_ref(raw)
