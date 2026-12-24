"""引文导出格式测试：逐字保留、坐标可回查、版本不混淆。"""

import pytest

from core.domain.errors import DomainInvariantError
from core.domain.models import EvidenceHit, ExpressionType, LicenseStatus, Verification
from core.domain.urn import build_urn
from core.services.citation import CitationContext, CitationStyle, format_citation


def _hit(translation: bool = False) -> EvidenceHit:
    urn = build_urn(
        "textimonium", "analects", "confucian_analects",
        "analects-en-legge" if translation else "analects-zh-original",
        "1.1", 0, 5,
    )
    return EvidenceHit(
        urn=urn,
        expression_id=urn.version,
        expression_type=ExpressionType.TRANSLATION if translation else ExpressionType.ORIGINAL,
        language="en" if translation else "zh-Hant",
        license_status=LicenseStatus.PUBLIC_DOMAIN,
        quote="學而時習之" if not translation else "Is it not pleasant to learn",
        char_start=0,
        char_end=5,
        verification=Verification.VERBATIM_OK,
        work_title="論語",
        translator="James Legge" if translation else None,
        license_evidence="test",
    )


def _ctx(translation: bool = False) -> CitationContext:
    return CitationContext(
        hit=_hit(translation),
        edition_note="Project Gutenberg #23839" if not translation else "Gutenberg #3330",
        source_url="https://www.gutenberg.org/ebooks/23839",
        accessed_on="2026-12-24",
    )


@pytest.mark.parametrize("style", list(CitationStyle))
def test_every_style_keeps_urn_and_valid_quote(style):
    text = format_citation(_ctx(), style)
    assert str(_hit().urn) in text
    if style in (CitationStyle.PLAIN, CitationStyle.MARKDOWN):
        assert "學而時習之" in text


def test_plain_distinguishes_translation_and_original():
    plain_zh = format_citation(_ctx(False), CitationStyle.PLAIN)
    plain_en = format_citation(_ctx(True), CitationStyle.PLAIN)
    assert "James Legge 译" in plain_en
    assert "James Legge 译" not in plain_zh
    assert "Project Gutenberg #23839" in plain_zh


def test_gbt7714_and_bibtex_include_access_date_and_url():
    gbt = format_citation(_ctx(), CitationStyle.GBT7714)
    bib = format_citation(_ctx(), CitationStyle.BIBTEX)
    assert "[2026-12-24]" in gbt
    assert "https://www.gutenberg.org/ebooks/23839" in gbt
    assert "urldate = {2026-12-24}" in bib
    assert "@misc{" in bib


def test_empty_quote_rejected():
    ctx = CitationContext(hit=_hit())
    object.__setattr__(ctx.hit, "quote", "")
    with pytest.raises(DomainInvariantError):
        format_citation(ctx, CitationStyle.PLAIN)
