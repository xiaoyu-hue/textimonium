"""本机 stdio 只读 MCP 证据服务契约测试。"""

from __future__ import annotations

import io
import json
import os
import sys
from pathlib import Path

import pytest

from apps.mcp.server import serve
from scripts.ingest import main as run_ingest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def db_path(tmp_path_factory):
    db = tmp_path_factory.mktemp("mcp") / "t.db"
    run_ingest(["--db", str(db)])
    return db


def _run_frames(db_path: Path, messages: list[dict]) -> list[dict]:
    stdin = io.StringIO("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in messages))
    stdout = io.StringIO()
    serve(db_path, stdin, stdout)
    return [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]


def test_stdio_handshake_and_readonly_tools(db_path):
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "catalog", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
         "params": {"name": "verify_quote", "arguments": {"quote": "學而時習之"}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call",
         "params": {"name": "verify_quote", "arguments": {"quote": "學而時習知"}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "unknown", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 8, "method": "nonexistent/method"},
    ]
    out = {r["id"]: r for r in _run_frames(db_path, messages) if "id" in r}
    assert len(out) == 8  # 通知不产生响应
    assert out[1]["result"]["serverInfo"]["name"] == "textimonium"
    assert out[2]["result"] == {}
    tools = {t["name"]: t for t in out[3]["result"]["tools"]}
    assert set(tools) == {"catalog", "query", "verify_quote", "resolve_urn", "get_context", "cite"}
    assert all(t["annotations"]["readOnlyHint"] is True for t in tools.values())
    assert len(out[4]["result"]["structuredContent"]["works"]) == 2

    hit = out[5]["result"]["structuredContent"]
    assert hit["status"] == "verified"
    assert hit["matches"][0]["quote"] == "學而時習之"
    assert hit["matches"][0]["char_start"] == 4
    assert "analects-zh-original" in hit["matches"][0]["urn"]
    assert hit["matches"][0]["verification"] == "VERBATIM_OK"

    refusal = out[6]["result"]["structuredContent"]
    assert refusal["status"] == "refusal"
    assert refusal["message"] == "库中无原文可引"
    assert refusal["gap_recorded"] is True
    assert out[7]["result"]["isError"] is True
    assert out[8]["error"]["code"] == -32601


def test_resolve_urn_context_and_cite(db_path):
    verified = _run_frames(db_path, [
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
         "params": {"name": "verify_quote", "arguments": {"quote": "道可道，非常道"}}},
    ])[0]["result"]["structuredContent"]
    urn = verified["matches"][0]["urn"]
    out = {r["id"]: r for r in _run_frames(db_path, [
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
         "params": {"name": "resolve_urn", "arguments": {"urn": urn}}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "get_context", "arguments": {"urn": urn}}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "cite", "arguments": {"urn": urn, "style": "gbt7714"}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
         "params": {"name": "query", "arguments": {"question": "量子纠缠实验验证"}}},
    ])}
    assert out[1]["result"]["structuredContent"]["quote"] == "道可道，非常道"
    assert any(cp["expression_id"] == "tao-en-legge" for cp in out[1]["result"]["structuredContent"]["counterparts"])
    assert out[2]["result"]["structuredContent"]["passages"]
    assert urn in out[3]["result"]["structuredContent"]["text"]
    assert out[4]["result"]["structuredContent"]["status"] == "refusal"


def test_stdio_entry_does_not_import_http_stack():
    """MCP 运行时只依赖标准库与内核/适配器，不加载本机 HTTP 服务栈。"""
    code = (
        "import sys; import scripts.mcp_server; "
        "assert 'uvicorn' not in sys.modules and 'fastapi' not in sys.modules"
    )
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    proc = __import__("subprocess").run(
        [sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True
    )
    assert proc.returncode == 0, proc.stderr


@pytest.mark.skipif(
    __import__("importlib.util", fromlist=["find_spec"]).find_spec("mcp") is None,
    reason="未安装官方 MCP SDK（可选互操作测试）",
)
def test_official_sdk_interop(db_path):
    import asyncio

    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    params = StdioServerParameters(
        command=sys.executable,
        args=[str(ROOT / "scripts" / "mcp_server.py"), "--db", str(db_path)],
        cwd=str(ROOT),
    )

    async def run():
        async with stdio_client(params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert "verify_quote" in {t.name for t in tools.tools}
                result = await session.call_tool("verify_quote", {"quote": "學而時習之"})
                assert result.is_error is False
                assert "學而時習之" in result.content[0].text
                refusal = await session.call_tool("query", {"question": "量子纠缠实验验证"})
                assert "库中无原文可引" in refusal.content[0].text

    asyncio.run(run())
