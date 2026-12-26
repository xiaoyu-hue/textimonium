"""查询路由。"""

from __future__ import annotations

from dataclasses import replace

from fastapi import APIRouter, Depends

from apps.api.dependencies import Container, get_container
from apps.api.schemas import QueryRequest, serialize_result
from core.services.presenter import present
from core.services.query_router import plan_query

router = APIRouter(prefix="/api", tags=["query"])


@router.post("/query")
def query(
    payload: QueryRequest,
    container: Container = Depends(get_container),
) -> dict[str, object]:
    plan = plan_query(
        payload.query,
        container.topics,
        container.retriever,
        container.corpus,
        limit_per_route=payload.limit_per_route,
        normalizer=container.normalizer,
        vocabulary=container.vocabulary,
    )
    if container.router is not None:
        plan = replace(
            plan,
            extra_hits=tuple(
                container.router.suggest_evidence_hits(payload.query, container.corpus)
            ),
        )
    return serialize_result(
        present(plan, container.corpus, record_gaps=not container.public_demo)
    )
