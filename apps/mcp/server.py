"""MCP stdio 服务主循环：只处理只读工具，不监听端口、不发起外部请求。"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, TextIO

from apps.mcp.protocol import (
    INVALID_PARAMS,
    INVALID_REQUEST,
    METHOD_NOT_FOUND,
    PARSE_ERROR,
    error,
    initialize_result,
    read_message,
    result,
    write_message,
)
from apps.mcp.context import EvidenceContext, open_context
from apps.mcp.tools import TOOL_DEFS, call_tool


def handle_message(
    message: dict[str, Any], ctx: EvidenceContext | None
) -> dict[str, Any] | None:
    """处理单条 JSON-RPC 消息；通知类返回 None。"""
    if message.get("jsonrpc") != "2.0":
        return error(message.get("id"), INVALID_REQUEST, "jsonrpc 必须为 2.0")
    method = message.get("method")
    msg_id = message.get("id")
    if not isinstance(method, str):
        return error(msg_id, INVALID_REQUEST, "缺少 method")
    if method == "notifications/initialized" or method.startswith("notifications/"):
        return None
    if method == "initialize":
        params = message.get("params") or {}
        return result(msg_id, initialize_result(params.get("protocolVersion")))
    if method == "ping":
        return result(msg_id, {})
    if method == "tools/list":
        return result(msg_id, {"tools": TOOL_DEFS})
    if method == "tools/call":
        params = message.get("params") or {}
        name = params.get("name")
        if not isinstance(name, str) or not name:
            return error(msg_id, INVALID_PARAMS, "tools/call 缺少工具名")
        arguments = params.get("arguments")
        if arguments is not None and not isinstance(arguments, dict):
            return error(msg_id, INVALID_PARAMS, "arguments 必须是对象")
        if ctx is None:
            return error(msg_id, INVALID_PARAMS, "工具调用前须先完成 initialize")
        return result(msg_id, call_tool(ctx, name, arguments))
    return error(msg_id, METHOD_NOT_FOUND, f"不支持的方法：{method}")


def serve(db_path: str | Path, stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> None:
    ctx = open_context(db_path)
    try:
        while True:
            try:
                message = read_message(stdin)
            except ValueError as exc:
                write_message(error(None, PARSE_ERROR, str(exc)), stdout)
                continue
            if message is None:
                break
            if not message:
                continue
            try:
                response = handle_message(message, ctx)
            except Exception as exc:  # noqa: BLE001 - 服务循环不得因单条请求退出
                print(f"mcp request failed: {exc}", file=sys.stderr)
                response = error(message.get("id"), -32603, "内部错误，详见 stderr")
            if response is not None:
                write_message(response, stdout)
    finally:
        ctx.conn.close()
