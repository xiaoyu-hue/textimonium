#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.lock
python scripts/ingest.py
echo "初始化完成。启动服务：uvicorn apps.api.main:app --host 127.0.0.1 --port 8765"
