import pytest

from core.domain.errors import LicenseDeniedError
from core.domain.license import (
    DISPLAY_COORDINATE,
    DISPLAY_EXCERPT,
    DISPLAY_FULL,
    INGEST,
    allowed,
    assert_allowed,
)
from core.domain.models import LicenseStatus
from core.services.authorization import resolve_display
from core.domain.models import Expression, ExpressionType


@pytest.mark.parametrize(
    "status,expected",
    [
        (LicenseStatus.PUBLIC_DOMAIN, {INGEST, DISPLAY_FULL, DISPLAY_EXCERPT, DISPLAY_COORDINATE}),
        (LicenseStatus.OPEN_LICENSE, {INGEST, DISPLAY_FULL, DISPLAY_EXCERPT, DISPLAY_COORDINATE}),
        (LicenseStatus.RESTRICTED, {DISPLAY_EXCERPT, DISPLAY_COORDINATE}),
        (LicenseStatus.OWNED_UNVERIFIED, set()),
    ],
)
def test_matrix(status, expected):
    for action in (INGEST, DISPLAY_FULL, DISPLAY_EXCERPT, DISPLAY_COORDINATE):
        assert allowed(status, action) is (action in expected)


def test_assert_denied():
    with pytest.raises(LicenseDeniedError):
        assert_allowed(LicenseStatus.RESTRICTED, DISPLAY_FULL)


def test_display_policy_excerpt():
    expr = Expression(
        expression_id="e1",
        work_id="w1",
        language="en",
        expression_type=ExpressionType.TRANSLATION,
        edition_note="test",
        license_status=LicenseStatus.RESTRICTED,
        license_evidence="test",
    )
    policy = resolve_display(expr, 40)
    assert policy.full is False
    assert policy.excerpt_chars == 40
    assert policy.notice == "该版本受版权限制，仅提供坐标"
