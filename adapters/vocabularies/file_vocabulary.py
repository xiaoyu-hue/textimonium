"""受控词表文件适配器：加载人工审核条目，输出检索候选词。"""

from __future__ import annotations

import json
from pathlib import Path

from adapters.text.opencc_normalizer import OpenccNormalizer
from core.services.vocabulary import ControlledEntry, expand_query, normalize_term


class FileVocabulary:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.entries = tuple(
            ControlledEntry(
                entry_id=item["entry_id"],
                canonical=item["canonical"],
                aliases=tuple(item.get("aliases", ())),
                broader=tuple(item.get("broader", ())),
                work_ids=tuple(item.get("work_ids", ())),
                review_status=item.get("review_status", "draft"),
            )
            for item in data["entries"]
        )
        self._fold = OpenccNormalizer().to_traditional

    def expand(self, query: str) -> list[str]:
        """对原查询与繁体变体分别扩展，合并去重后返回候选词。"""
        result: list[str] = []
        seen: set[str] = set()
        for text in (query, self._fold(query)):
            for term in expand_query(text, self.entries, fold=self._fold):
                key = normalize_term(term, self._fold)
                if key not in seen:
                    seen.add(key)
                    result.append(term)
        return result
