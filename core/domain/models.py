"""领域值对象与实体。"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum

from core.domain.errors import DomainInvariantError
from core.domain.urn import CtsUrn


class ExpressionType(str, Enum):
    ORIGINAL = "original"
    CRITICAL = "critical"
    TRANSLATION = "translation"
    COMMENTARY = "commentary"


class LicenseStatus(str, Enum):
    PUBLIC_DOMAIN = "public_domain"
    OPEN_LICENSE = "open_license"
    RESTRICTED = "restricted"
    OWNED_UNVERIFIED = "owned_unverified"


class RouteType(str, Enum):
    CONCEPT = "concept"
    FRAGMENT = "fragment"
    STANCE = "stance"


class Verification(str, Enum):
    VERBATIM_OK = "VERBATIM_OK"
    NOT_FOUND = "NOT_FOUND"


class RefusalReason(str, Enum):
    """拒答原因。

    命名即所见：每个值描述「为什么拒答」，不借用机制名。
    `DEGRADED_TIMEOUT` 保留给降级扫描真的超时（对应 E-004），V0.1 未触发；
    短词降级后无命中属于「无命中」，用 `DEGRADED_NO_HIT`。
    """

    NO_VERBATIM_EVIDENCE = "NO_VERBATIM_EVIDENCE"
    DEGRADED_NO_HIT = "DEGRADED_NO_HIT"
    DEGRADED_TIMEOUT = "DEGRADED_TIMEOUT"


class Stance(str, Enum):
    SUPPORT = "support"
    OPPOSE = "oppose"
    NEUTRAL = "neutral"
    UNSPECIFIED = "unspecified"


@dataclass(frozen=True)
class WorkUrn:
    """作品级 CTS URN 前缀（命名空间、作者组、作品）。

    与版本标识（expression_id）共同构成完整坐标，避免展示层写死单本书。
    """

    namespace: str = "textimonium"
    textgroup: str = ""
    work: str = ""

    def __post_init__(self) -> None:
        if not all(re.fullmatch(r"[A-Za-z0-9_-]+", part)
                   for part in (self.namespace, self.textgroup, self.work)):
            raise DomainInvariantError("作品 URN 字段只能包含字母、数字、下划线与连字符")


@dataclass(frozen=True)
class Expression:
    expression_id: str
    work_id: str
    language: str
    expression_type: ExpressionType
    edition_note: str
    license_status: LicenseStatus
    license_evidence: str
    translator: str | None = None
    source_url: str | None = None


@dataclass(frozen=True)
class Passage:
    passage_id: int | None
    expression_id: str
    logical_passage: str
    body: str
    char_start: int
    char_end: int


@dataclass(frozen=True)
class TopicCoordinate:
    topic_id: int
    canonical_topic: str
    stance: Stance
    urn: str
    target_ref: str
    rationale: str
    review_status: str = "approved"


@dataclass(frozen=True)
class EvidenceHit:
    """通过逐字校验的证据对象。构造时强制 INV-1。"""

    urn: CtsUrn
    expression_id: str
    expression_type: ExpressionType
    language: str
    license_status: LicenseStatus
    quote: str
    char_start: int
    char_end: int
    verification: Verification = Verification.VERBATIM_OK
    work_title: str = ""
    translator: str | None = None
    license_evidence: str = ""
    counterparts: list["EvidenceHit"] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.verification is not Verification.VERBATIM_OK:
            raise DomainInvariantError("未通过逐字校验的文本不得构造为证据")
        if not self.quote or self.char_end <= self.char_start:
            raise DomainInvariantError("引文与字符偏移不合法")


@dataclass(frozen=True)
class RefusalResult:
    reason: RefusalReason
    message: str
    gap_recorded: bool


@dataclass(frozen=True)
class QueryResult:
    status: str
    degraded: bool = False
    groups: list[tuple[str, list[EvidenceHit]]] = field(default_factory=list)
    conflict_note: str | None = None
