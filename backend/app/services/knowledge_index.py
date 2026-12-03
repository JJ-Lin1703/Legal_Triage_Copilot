"""RAG 式离线检索服务。

演示环境不引入向量数据库，采用「关键词命中 + 字词重合度 + 字段加权」的
轻量检索方案模拟召回与重排，并返回可直接渲染的引用片段。
"""

from __future__ import annotations

import html
import re
import time
from typing import Any

from app.data.knowledge import CATEGORIES, DOC_INDEX, KNOWLEDGE_DOCS

CATEGORY_LABELS = {item["id"]: item["name"] for item in CATEGORIES}
RELATED_STEP_LABELS = {
    "loss": "损失甄别",
    "duty": "义务识别",
    "breach": "违反判断",
    "causation": "因果过滤",
}
SUGGESTED_QUERIES = [
    "纯粹经济损失 注意义务",
    "法定作为义务 规范性质",
    "RAG 幻觉 技术可行",
    "显著提示说明义务",
    "因果关系 可预见性",
]

_LATIN_RE = re.compile(r"[a-zA-Z0-9]+")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]+")


def _tokenize(text: str) -> list[str]:
    """中文按字 + 二元组切分，英文/数字按词切分。"""
    text = text.lower()
    tokens: list[str] = []
    for word in _LATIN_RE.findall(text):
        tokens.append(word)
    for block in _CJK_RE.findall(text):
        tokens.extend(block)
        tokens.extend(block[i : i + 2] for i in range(len(block) - 1))
    return [token for token in tokens if token.strip()]


def _highlight(text: str, terms: list[str]) -> str:
    """先转义再做命中高亮，避免 XSS。"""
    escaped = html.escape(text)
    normalized = [term for term in terms if term and len(term) <= 30]
    # 长词优先，避免短词切割长词
    for term in sorted(set(normalized), key=len, reverse=True):
        if not term.strip():
            continue
        pattern = re.escape(html.escape(term))
        escaped = re.sub(pattern, lambda m: f"<mark>{m.group(0)}</mark>", escaped, flags=re.IGNORECASE)
    return escaped


def _make_snippet(doc: dict[str, Any], query: str, terms: list[str]) -> str:
    content: str = doc["content"]
    position = -1
    for candidate in [query, *terms]:
        if not candidate:
            continue
        position = content.find(candidate)
        if position >= 0:
            break
    if position < 0:
        position = 0
    start = max(0, position - 48)
    end = min(len(content), position + 128)
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(content) else ""
    return prefix + _highlight(content[start:end], terms) + suffix


def _score_doc(doc: dict[str, Any], query: str, query_tokens: set[str]) -> tuple[float, list[str]]:
    matches: list[str] = []
    score = 0.0
    lowered = query.lower().strip()

    if lowered:
        if lowered in doc["title"].lower():
            score += 42
            matches.append(query)
        if lowered in doc["summary"].lower():
            score += 16
            matches.append(query)
        if lowered in doc["content"].lower():
            score += 10
            matches.append(query)

    keywords = doc.get("keywords", [])
    for keyword in keywords:
        if keyword.lower() in lowered:
            score += 13
            matches.append(keyword)

    for tag in doc.get("tags", []):
        if tag.lower() in lowered:
            score += 7
            matches.append(tag)

    doc_tokens = set(_tokenize(" ".join([doc["title"], doc["summary"], doc["content"], " ".join(keywords)])))
    if query_tokens:
        overlap = len(query_tokens & doc_tokens) / len(query_tokens)
        score += overlap * 30

    for point in doc.get("key_points", []):
        if lowered and lowered in point.lower():
            score += 5
    return score, matches


def search(query: str, category: str = "all", top_k: int = 6) -> dict[str, Any]:
    started = time.perf_counter()
    query = (query or "").strip()
    category = category if category in CATEGORY_LABELS else "all"
    query_tokens = set(_tokenize(query))

    candidates = [
        doc for doc in KNOWLEDGE_DOCS if category == "all" or doc["category"] == category
    ]

    scored: list[tuple[float, dict[str, Any], list[str]]] = []
    for doc in candidates:
        score, matches = _score_doc(doc, query, query_tokens)
        if not query:
            # 空查询时按类别优先级展示
            score = {"case": 52, "statute": 46, "scholarship": 40, "technical": 36, "comparative": 32}.get(
                doc["category"], 30
            )
        if score > 0:
            scored.append((score, doc, matches))

    scored.sort(key=lambda item: item[0], reverse=True)
    top = scored[:top_k]
    max_score = max((item[0] for item in top), default=1.0)

    hits = []
    for score, doc, matches in top:
        normalized = int(min(99, max(20, round(score / max_score * 88 + 10))))
        terms = [term for term in dict.fromkeys(matches) if term]
        hits.append(
            {
                "id": doc["id"],
                "title": doc["title"],
                "category": doc["category"],
                "category_label": CATEGORY_LABELS.get(doc["category"], doc["category"]),
                "source": doc["source"],
                "article": doc["article"],
                "tags": doc["tags"],
                "summary": doc["summary"],
                "snippet": _make_snippet(doc, query, terms),
                "score": normalized,
                "related_step": RELATED_STEP_LABELS.get(doc["related_step"], doc["related_step"]),
            }
        )

    return {
        "query": query,
        "category": category,
        "total": len(scored),
        "took_ms": round((time.perf_counter() - started) * 1000, 2),
        "hits": hits,
        "suggested_queries": SUGGESTED_QUERIES,
    }


def get_document(doc_id: str) -> dict[str, Any] | None:
    doc = DOC_INDEX.get(doc_id)
    if not doc:
        return None
    return {
        **doc,
        "category_label": CATEGORY_LABELS.get(doc["category"], doc["category"]),
    }


def get_citation(doc_id: str, length: int = 120) -> dict[str, Any] | None:
    doc = DOC_INDEX.get(doc_id)
    if not doc:
        return None
    snippet = doc["content"]
    if len(snippet) > length:
        snippet = snippet[:length] + "…"
    return {
        "id": doc["id"],
        "title": doc["title"],
        "source": doc["source"],
        "category": CATEGORY_LABELS.get(doc["category"], doc["category"]),
        "snippet": snippet,
    }


def stats() -> dict[str, Any]:
    counts = {item["id"]: 0 for item in CATEGORIES}
    for doc in KNOWLEDGE_DOCS:
        counts[doc["category"]] = counts.get(doc["category"], 0) + 1
        counts["all"] += 1
    return {
        "total": len(KNOWLEDGE_DOCS),
        "counts": counts,
        "categories": CATEGORIES,
        "suggested_queries": SUGGESTED_QUERIES,
        "engine": "keyword-overlap · in-memory index",
    }
