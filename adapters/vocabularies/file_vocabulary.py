"""受控词表文件适配器：加载人工审核条目，输出检索候选词。"""

from __future__ import annotations

import json
from pathlib import Path

from adapters.text.opencc_normalizer import OpenccNormalizer
from core.services.vocabulary import ControlledEntry, expand_query, normalize_term

VOCAB_DIR = Path(__file__).resolve().parents[2] / "corpora" / "vocabularies"


def _read_entries(path: Path) -> list[ControlledEntry]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [
        ControlledEntry(
            entry_id=item["entry_id"],
            canonical=item["canonical"],
            aliases=tuple(item.get("aliases", ())),
            broader=tuple(item.get("broader", ())),
            work_ids=tuple(item.get("work_ids", ())),
            review_status=item.get("review_status", "draft"),
            origin=item.get("origin", "manual"),
        )
        for item in data["entries"]
    ]


class FileVocabulary:
    def __init__(self, path: str | Path, extra_paths: tuple[str | Path, ...] = ()) -> None:
        self.path = Path(path)
        self.entries = tuple(_read_entries(self.path) + [
            entry for extra in extra_paths for entry in _read_entries(Path(extra))
        ])
        self._fold = OpenccNormalizer().to_traditional

    @classmethod
    def load_default(cls) -> "FileVocabulary":
        """加载人工词表与全自动派生词表（后者可不存在或整文件删除）。"""
        return cls(VOCAB_DIR / "core.json", (VOCAB_DIR / "auto.json",))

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
