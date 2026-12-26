#!/usr/bin/env bash
# 文证一键启动：创建本机虚拟环境、安装锁定依赖、导入语料、派生自动词表、启动本机服务。
# 全程本机运行，服务仅绑定 127.0.0.1，不发起外部网络请求（除首次安装锁定依赖）。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

PORT="${PORT:-8765}"
NO_START=0
for arg in "$@"; do
  case "$arg" in
    --no-start) NO_START=1 ;;
    --port=*) PORT="${arg#--port=}" ;;
    -h|--help)
      echo "用法：./bootstrap.sh [--no-start] [--port=8765]"
      echo "  --no-start  只准备环境与语料，不启动服务"
      echo "  --port      本机服务端口，默认 8765"
      exit 0
      ;;
    *) echo "未知参数：$arg" >&2; exit 2 ;;
  esac
done

find_python() {
  local candidate
  for candidate in python3.11 python3.12 python3.13 python3; do
    if command -v "$candidate" >/dev/null 2>&1; then
      local ver
      ver="$("$candidate" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || true)"
      if [ -n "$ver" ] && [ "$(printf '%s\n%s\n' '3.11' "$ver" | sort -V | head -1)" = '3.11' ]; then
        echo "$candidate"
        return 0
      fi
    fi
  done
  return 1
}

PYTHON="$(find_python || true)"
if [ -z "$PYTHON" ]; then
  echo "需要 Python 3.11 或更高版本；请先安装后重新运行本脚本。" >&2
  exit 1
fi
echo "[1/5] 使用 $PYTHON ($("$PYTHON" -V 2>&1))"

if [ ! -x .venv/bin/python ]; then
  echo "[2/5] 创建本机虚拟环境 .venv"
  "$PYTHON" -m venv .venv
else
  echo "[2/5] 已存在虚拟环境 .venv，跳过创建"
fi

echo "[3/5] 安装 requirements.lock 锁定依赖"
.venv/bin/python -m pip install -q -r requirements.lock

echo "[4/5] 导入已核验公版语料并全自动派生词表（幂等）"
.venv/bin/python scripts/ingest.py
.venv/bin/python scripts/auto_vocab.py

if [ "$NO_START" -eq 1 ]; then
  echo "环境准备完成。启动服务：.venv/bin/python -m uvicorn apps.api.main:app --host 127.0.0.1 --port $PORT"
  exit 0
fi

echo "[5/5] 启动本机服务 http://127.0.0.1:$PORT"
echo "示例查询：curl -sS -X POST http://127.0.0.1:$PORT/api/query -H 'Content-Type: application/json' -d '{\"query\":\"仁是什么\"}'"
exec .venv/bin/python -m uvicorn apps.api.main:app --host 127.0.0.1 --port "$PORT"
