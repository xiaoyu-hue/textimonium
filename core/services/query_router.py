"""三路查询路由编排。"""

from __future__ import annotations

from dataclasses import dataclass

from core.domain.errors import EmptyQueryError
from core.domain.models import RouteType, Stance, TopicCoordinate
from core.ports.corpus import CorpusRepository
from core.ports.normalizer import IdentityNormalizer, QueryNormalizer
from core.ports.retriever import FragmentCandidate, Retriever
from core.ports.topics import TopicIndex


@dataclass(frozen=True)
class RoutePlan:
    raw_query: str
    topics: list[TopicCoordinate]
    fragments: list[FragmentCandidate]
    degraded: bool
    routes: tuple[RouteType, ...]
    fragment_query: str = ""


def plan_query(
    raw_query: str,
    topics: TopicIndex,
    retriever: Retriever,
    corpus: CorpusRepository,
    limit_per_route: int = 10,
    normalizer: QueryNormalizer | None = None,
) -> RoutePlan:
    """按查询内容并行收集主题索引与字面片段候选。"""
    query = raw_query.strip()
    if not query:
        raise EmptyQueryError("查询不能为空")

    expressions = corpus.list_expressions()
    expression_ids = [e.expression_id for e in expressions if e.expression_id]

    topic_hits = topics.lookup(query)
    degraded = len(query) < 3
    fragment_hits = retriever.search_fragment(query, expression_ids, limit=limit_per_route)
    fragment_query = query

    # 简体输入不直接命中繁体正文：仅在原字面无候选时生成繁体查询变体，
    # 且展示引文仍由逐字闸门按库内字面校验（INV-1）。
    if not topic_hits or not fragment_hits:
        normalizer = normalizer or IdentityNormalizer()
        traditional = normalizer.to_traditional(query)
        if traditional != query:
            if not topic_hits:
                topic_hits = topics.lookup(traditional)
            if not fragment_hits:
                variant_hits = retriever.search_fragment(
                    traditional, expression_ids, limit=limit_per_route
                )
                if variant_hits:
                    fragment_hits = variant_hits
                    fragment_query = traditional

    routes: list[RouteType] = []
    if topic_hits:
        stances = {t.stance for t in topic_hits}
        if stances & {Stance.SUPPORT, Stance.OPPOSE}:
            routes.append(RouteType.STANCE)
        else:
            routes.append(RouteType.CONCEPT)
    if fragment_hits:
        routes.append(RouteType.FRAGMENT)
    if not routes:
        routes.append(RouteType.FRAGMENT if degraded else RouteType.CONCEPT)

    return RoutePlan(
        raw_query=query,
        topics=topic_hits,
        fragments=fragment_hits,
        degraded=degraded,
        routes=tuple(routes),
        fragment_query=fragment_query,
    )
