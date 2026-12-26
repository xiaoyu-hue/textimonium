"""三路查询路由编排。"""

from __future__ import annotations

from dataclasses import dataclass

from core.domain.errors import EmptyQueryError
from core.domain.models import EvidenceHit, RouteType, Stance, TopicCoordinate
from core.ports.corpus import CorpusRepository
from core.ports.normalizer import IdentityNormalizer, QueryNormalizer
from core.ports.retriever import FragmentCandidate, Retriever
from core.ports.topics import TopicIndex
from core.ports.vocabulary import Vocabulary


@dataclass(frozen=True)
class RoutePlan:
    raw_query: str
    topics: list[TopicCoordinate]
    fragments: list[FragmentCandidate]
    degraded: bool
    routes: tuple[RouteType, ...]
    fragment_query: str = ""
    extra_hits: tuple[EvidenceHit, ...] = ()


def _merge_topics(base: list[TopicCoordinate], extra: list[TopicCoordinate]) -> list[TopicCoordinate]:
    seen = {t.urn for t in base}
    result = list(base)
    for topic in extra:
        if topic.urn not in seen:
            seen.add(topic.urn)
            result.append(topic)
    return result


def plan_query(
    raw_query: str,
    topics: TopicIndex,
    retriever: Retriever,
    corpus: CorpusRepository,
    limit_per_route: int = 10,
    normalizer: QueryNormalizer | None = None,
    vocabulary: Vocabulary | None = None,
    max_vocab_terms: int = 6,
) -> RoutePlan:
    """按查询内容收集主题索引与字面片段候选；必要时用受控词表扩展候选。

    所有扩展只产生候选，不改写正文，不绕过逐字校验闸门与授权门控（INV-1 / INV-4）。
    """
    query = raw_query.strip()
    if not query:
        raise EmptyQueryError("查询不能为空")

    expressions = corpus.list_expressions()
    expression_ids = [e.expression_id for e in expressions if e.expression_id]

    topic_hits = topics.lookup(query)
    degraded = len(query) < 3
    fragment_hits = retriever.search_fragment(query, expression_ids, limit=limit_per_route)
    fragment_query = query

    normalizer = normalizer or IdentityNormalizer()
    traditional = normalizer.to_traditional(query)

    # 简体输入不直接命中繁体正文：仅在原字面无候选时生成繁体查询变体，
    # 且展示引文仍由逐字闸门按库内字面校验（INV-1）。
    if traditional != query and (not topic_hits or not fragment_hits):
        if not topic_hits:
            topic_hits = topics.lookup(traditional)
        if not fragment_hits:
            variant_hits = retriever.search_fragment(
                traditional, expression_ids, limit=limit_per_route
            )
            if variant_hits:
                fragment_hits = variant_hits
                fragment_query = traditional

    # V0.2 方案 B：仅当两路候选皆空时，用词表把已审核的问法映射到已审核主题坐标。
    # 绝不扩展字面片段路、不做子串推断，保持 AC-03 与 AC-07 语义不变。
    if vocabulary is not None and not topic_hits and not fragment_hits:
        seen_terms: set[str] = set()
        terms: list[str] = []
        excluded = {query.casefold(), traditional.casefold()}
        for source in (query, traditional):
            for term in vocabulary.expand(source):
                key = term.casefold()
                if key not in seen_terms and key not in excluded:
                    seen_terms.add(key)
                    terms.append(term)
        for term in terms[:max_vocab_terms]:
            topic_hits = _merge_topics(topic_hits, topics.lookup(term))
            if topic_hits:
                break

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
