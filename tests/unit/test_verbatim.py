from core.domain.models import Verification
from core.services.verbatim import verify


def test_exact_match_with_offset():
    body = "子曰：「學而時習之，不亦說乎？」"
    verdict = verify(body, "學而時習之", 100)
    assert verdict.status is Verification.VERBATIM_OK
    assert verdict.abs_start == 104
    assert verdict.abs_end == 109


def test_reject_near_miss():
    body = "子曰：「學而時習之，不亦說乎？」"
    assert verify(body, "学而时习之", 0).status is Verification.NOT_FOUND
    assert verify(body, "學而時習", 0).status is Verification.VERBATIM_OK


def test_reject_empty_or_oversized():
    body = "abc"
    assert verify(body, "", 0).status is Verification.NOT_FOUND
    assert verify(body, "abcd", 0).status is Verification.NOT_FOUND


def test_special_characters_literal():
    body = '<script>alert("x")</script>'
    verdict = verify(body, '<script>alert("x")</script>', 7)
    assert verdict.status is Verification.VERBATIM_OK
    assert verdict.abs_start == 7
