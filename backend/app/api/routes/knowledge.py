"""知识库检索与文献详情。"""

from fastapi import APIRouter, HTTPException

from app.data.knowledge import CATEGORIES, KNOWLEDGE_DOCS
from app.schemas.common import ApiResponse
from app.schemas.knowledge import KnowledgeDocDetail, SearchRequest, SearchResponse
from app.services import knowledge_index

router = APIRouter()


@router.get("/documents", response_model=ApiResponse[list[dict]], summary="文献列表")
def documents(category: str = "all") -> ApiResponse[list[dict]]:
    if category not in {item["id"] for item in CATEGORIES}:
        raise HTTPException(status_code=400, detail="未知的文献分类")
    items = [
        {
            "id": doc["id"],
            "title": doc["title"],
            "category": doc["category"],
            "category_label": knowledge_index.CATEGORY_LABELS[doc["category"]],
            "source": doc["source"],
            "article": doc["article"],
            "tags": doc["tags"],
            "summary": doc["summary"],
            "related_step": knowledge_index.RELATED_STEP_LABELS[doc["related_step"]],
        }
        for doc in KNOWLEDGE_DOCS
        if category == "all" or doc["category"] == category
    ]
    return ApiResponse(data=items)


@router.get("/documents/{doc_id}", response_model=ApiResponse[KnowledgeDocDetail], summary="文献详情")
def document_detail(doc_id: str) -> ApiResponse[KnowledgeDocDetail]:
    doc = knowledge_index.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文献不存在")
    return ApiResponse(data=doc)


@router.post("/search", response_model=ApiResponse[SearchResponse], summary="RAG 式检索")
def search(payload: SearchRequest) -> ApiResponse[SearchResponse]:
    result = knowledge_index.search(payload.query, payload.category, payload.top_k)
    return ApiResponse(data=result)


@router.get("/stats", response_model=ApiResponse[dict], summary="知识库统计")
def stats() -> ApiResponse[dict]:
    return ApiResponse(data=knowledge_index.stats())
