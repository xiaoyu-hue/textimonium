"""查询侧繁简归一化与逐字闸门的协作测试。"""

from adapters.text.opencc_normalizer import OpenccNormalizer
from core.domain.models import Verification
from core.ports.normalizer import IdentityNormalizer
from core.services.verbatim import verify


def test_opencc_normalizer_converts_query():
    normalizer = OpenccNormalizer()
    assert normalizer.to_traditional("学而时习之") == "學而時習之"


def test_identity_normalizer_is_noop():
    assert IdentityNormalizer().to_traditional("学而时习之") == "学而时习之"


def test_normalized_candidate_still_requires_verbatim_in_corpus():
    body = "子曰：「學而時習之」"
    simplified = "学而时习之"
    traditional = OpenccNormalizer().to_traditional(simplified)
    assert verify(body, simplified, 0).status is Verification.NOT_FOUND
    verdict = verify(body, traditional, 0)
    assert verdict.status is Verification.VERBATIM_OK
    assert body[verdict.abs_start : verdict.abs_end] == traditional
