"""知识库检索的数据契约。"""

from __future__ import annotations

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(default="", max_length=200)
    category: str = "all"
    top_k: int = Field(default=6, ge=1, le=20)


class SearchHit(BaseModel):
    id: str
    title: str
    category: str
    category_label: str
    source: str
    article: str
    tags: list[str]
    summary: str
    snippet: str
    score: int
    related_step: str


class SearchResponse(BaseModel):
    query: str
    category: str
    total: int
    took_ms: float
    hits: list[SearchHit]
    suggested_queries: list[str]


class KnowledgeDocDetail(BaseModel):
    id: str
    title: str
    category: str
    category_label: str
    source: str
    article: str
    tags: list[str]
    summary: str
    content: str
    key_points: list[str]
    related_step: str
    citation: str
