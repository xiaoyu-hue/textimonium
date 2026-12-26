"""对接用户本机运行的模型服务：只取回响应中的 CTS URN，禁止外部地址。"""

from __future__ import annotations

import json
import re
import urllib.request
from urllib.parse import urlparse

from apps.router.contract import guarded_hits
from core.domain.models import EvidenceHit
from core.ports.corpus import CorpusRepository

_URN = re.compile(r"urn:cts:[A-Za-z0-9_.:@-]+")


class LocalHttpRouter:
    def __init__(self, url: str, timeout: float = 2.0) -> None:
        parsed = urlparse(url)
        if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost"}:
            raise ValueError("本地模型路由只允许 http://127.0.0.1 或 http://localhost")
        self.url = url
        self.timeout = timeout

    def suggest_urns(self, question: str) -> list[str]:
        body = json.dumps({"question": question}).encode("utf-8")
        req = urllib.request.Request(
            self.url, data=body, headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read(65536).decode("utf-8"))
        except Exception:
            return []
        raw = payload.get("urns", []) if isinstance(payload, dict) else []
        if not isinstance(raw, list):
            return []
        return list(dict.fromkeys(m.group(0) for item in raw if isinstance(item, str) for m in [_URN.search(item)] if m))

    def suggest_evidence_hits(
        self, question: str, corpus: CorpusRepository
    ) -> list[EvidenceHit]:
        return guarded_hits(self.suggest_urns(question), corpus)
