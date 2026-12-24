"""MCP stdio 传输的 JSON-RPC 2.0 帧编解码（仅用标准库）。

stdout 只写协议帧；诊断信息一律写 stderr。不监听任何端口、不发起网络请求。
"""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

PROTOCOL_VERSION = "2025-06-18"
SERVER_NAME = "textimonium"
SERVER_VERSION = "0.1.0"

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603


def read_message(stream: TextIO = sys.stdin) -> dict[str, Any] | None:
    """读一行 JSON-RPC 消息；EOF 返回 None。"""
    line = stream.readline()
    if not line:
        return None
    line = line.strip()
    if not line:
        return {}
    try:
        data = json.loads(line)
    except json.JSONDecodeError as exc:
        raise ValueError("JSON 解析失败") from exc
    if not isinstance(data, dict):
        raise ValueError("JSON-RPC 消息必须是对象")
    return data


def write_message(payload: dict[str, Any], stream: TextIO = sys.stdout) -> None:
    stream.write(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")
    stream.flush()


def result(id_value: Any, data: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": id_value, "result": data}


def error(id_value: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": id_value, "error": {"code": code, "message": message}}


def initialize_result(requested_version: str | None) -> dict[str, Any]:
    return {
        "protocolVersion": requested_version or PROTOCOL_VERSION,
        "capabilities": {"tools": {"listChanged": False}},
        "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
        "instructions": (
            "文证本机证据引擎：只提供只读逐字引文核验与坐标查询。"
            "展示引文必须在入库正文中逐字命中；库中无据时必须拒答。"
        ),
    }
