"""本机服务装配：启动时初始化 schema，每个请求使用独立 SQLite 连接。"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from fastapi import Request

from adapters.sqlite.connection import connect, init_db
from adapters.vocabularies.file_vocabulary import FileVocabulary
from adapters.text.opencc_normalizer import OpenccNormalizer
from adapters.sqlite.corpus_repo import SqliteCorpusRepository
from adapters.sqlite.retriever import SqliteRetriever
from adapters.topics.file_index import SqliteTopicIndex
from core.ports.corpus import CorpusRepository
from core.ports.normalizer import QueryNormalizer
from core.ports.retriever import Retriever
from core.ports.topics import TopicIndex
from core.ports.vocabulary import Vocabulary
from dataclasses import dataclass

_SHARED_VOCABULARY = FileVocabulary.load_default()


def _load_optional_router():
    """动态加载 V0.3 可选路由；删除 apps/router/ 后自动降级为 None。"""
    try:
        from apps.router import load_optional_router
    except ImportError:
        return None
    return load_optional_router()


@dataclass
class Container:
    db_path: str
    conn: object
    corpus: CorpusRepository
    retriever: Retriever
    topics: TopicIndex
    normalizer: QueryNormalizer
    vocabulary: Vocabulary
    public_demo: bool = False
    router: object | None = None


def initialize(db_path: str | Path) -> None:
    conn = connect(db_path)
    try:
        init_db(conn)
    finally:
        conn.close()


def get_container(request: Request) -> Iterator[Container]:
    conn = connect(request.app.state.db_path)
    try:
        yield Container(
            db_path=str(request.app.state.db_path),
            conn=conn,
            corpus=SqliteCorpusRepository(conn),
            retriever=SqliteRetriever(conn),
            topics=SqliteTopicIndex(conn),
            normalizer=OpenccNormalizer(),
            vocabulary=_SHARED_VOCABULARY,
            public_demo=bool(getattr(request.app.state, "public_demo", False)),
            router=_load_optional_router(),
        )
    finally:
        conn.close()
