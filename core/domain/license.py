"""逐本授权判定规则（INV-4）。"""

from __future__ import annotations

from core.domain.errors import LicenseDeniedError
from core.domain.models import LicenseStatus

INGEST = "ingest"
DISPLAY_FULL = "display_full"
DISPLAY_EXCERPT = "display_excerpt"
DISPLAY_COORDINATE = "display_coordinate"

ACTION_MATRIX: dict[LicenseStatus, frozenset[str]] = {
    LicenseStatus.PUBLIC_DOMAIN: frozenset(
        {INGEST, DISPLAY_FULL, DISPLAY_EXCERPT, DISPLAY_COORDINATE}
    ),
    LicenseStatus.OPEN_LICENSE: frozenset(
        {INGEST, DISPLAY_FULL, DISPLAY_EXCERPT, DISPLAY_COORDINATE}
    ),
    LicenseStatus.RESTRICTED: frozenset({DISPLAY_EXCERPT, DISPLAY_COORDINATE}),
    LicenseStatus.OWNED_UNVERIFIED: frozenset(),
}


def allowed(status: LicenseStatus, action: str) -> bool:
    return action in ACTION_MATRIX[status]


def assert_allowed(status: LicenseStatus, action: str) -> None:
    if not allowed(status, action):
        raise LicenseDeniedError(f"status={status.value}, action={action}")
