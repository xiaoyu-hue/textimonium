"""领域错误与错误码定义。"""

from __future__ import annotations


class DomainError(Exception):
    code: str = "E-000"
    message: str = "未分类领域错误"

    def __init__(self, detail: str = "") -> None:
        self.detail = detail
        super().__init__(f"{self.code} {self.message}" + (f": {detail}" if detail else ""))


class EmptyQueryError(DomainError):
    code = "E-001"
    message = "查询为空或参数格式错误"


class InvalidUrnError(DomainError):
    code = "E-002"
    message = "CTS 坐标语法错误"


class LicenseDeniedError(DomainError):
    code = "E-003"
    message = "授权不足，禁止该操作"


class DegradedScanTimeoutError(DomainError):
    code = "E-004"
    message = "短词降级扫描超时"


class PassageNotFoundError(DomainError):
    code = "E-005"
    message = "坐标指向的段落不存在"


class DatabaseUnavailableError(DomainError):
    code = "E-006"
    message = "本机数据库不可用"


class LicenseRecordMissingError(DomainError):
    code = "E-007"
    message = "导入批次缺少授权登记记录"


class CoordinateConflictError(DomainError):
    code = "E-008"
    message = "导入批次出现坐标冲突"


class DomainInvariantError(DomainError):
    code = "E-009"
    message = "违反核心不变量"
