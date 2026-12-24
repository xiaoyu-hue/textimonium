"""MCP 工具清单与只读分发。"""

from __future__ import annotations

import json
from typing import Any

from apps.mcp.context import EvidenceContext
from apps.mcp.operations import DISPATCH
from core.domain.errors import EmptyQueryError, DomainInvariantError, InvalidUrnError, PassageNotFoundError
from core.services.citation import CitationStyle

TOOL_DEFS: list[dict[str, Any]] = [
    {
        "name": "catalog",
        "description": "列出已入库作品、版本与逐本授权状态（只读）。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "destructiveHint": False},
    },
    {
        "name": "query",
        "description": "用问题或线索检索原典坐标；无逐字命中时拒答并记缺口，不生成摘要。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "minLength": 1, "maxLength": 500},
                "limit_per_route": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
            },
            "required": ["question"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False},
    },
    {
        "name": "verify_quote",
        "description": "把一段引文交给逐字闸门核验，返回逐字命中的精确坐标、字符偏移与授权状态；无命中则拒答。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "quote": {"type": "string", "minLength": 1, "maxLength": 500},
                "expression_id": {"type": "string"},
                "logical_passage": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20},
            },
            "required": ["quote"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False},
    },
    {
        "name": "resolve_urn",
        "description": "按 CTS URN 回读并逐字校验证据，附同坐标的原本/译本对勘。",
        "inputSchema": {
            "type": "object",
            "properties": {"urn": {"type": "string", "minLength": 1}},
            "required": ["urn"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False},
    },
    {
        "name": "get_context",
        "description": "取某坐标前后相邻段落，供人工判断该句是否回答问题。",
        "inputSchema": {
            "type": "object",
            "properties": {"urn": {"type": "string", "minLength": 1}},
            "required": ["urn"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False},
    },
    {
        "name": "cite",
        "description": "按指定格式导出已逐字校验的可复现引文（含完整 URN 与底本来源）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "urn": {"type": "string", "minLength": 1},
                "style": {
                    "type": "string",
                    "enum": [s.value for s in CitationStyle],
                    "default": "plain",
                },
            },
            "required": ["urn"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False},
    },
]

_TOOL_ERRORS = (EmptyQueryError, DomainInvariantError, InvalidUrnError, PassageNotFoundError, ValueError)


def call_tool(ctx: EvidenceContext, name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    handler = DISPATCH.get(name)
    if handler is None:
        payload = {"status": "error", "code": "UnknownTool", "message": f"未知工具：{name}"}
        return {
            "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}],
            "structuredContent": payload,
            "isError": True,
        }
    try:
        data = handler(ctx, arguments or {})
        is_error = False
    except _TOOL_ERRORS as exc:
        data = {"status": "error", "code": type(exc).__name__, "message": str(exc)}
        is_error = True
    return {
        "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
        "structuredContent": data,
        "isError": is_error,
    }
