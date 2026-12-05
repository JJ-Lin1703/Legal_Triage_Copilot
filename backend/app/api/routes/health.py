"""健康检查。"""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.common import ApiResponse

router = APIRouter()

TZ = timezone(timedelta(hours=8))


@router.get("/health", response_model=ApiResponse[dict], summary="服务健康检查")
def health() -> ApiResponse[dict]:
    return ApiResponse(
        data={
            "status": "ok",
            "version": settings.app_version,
            "knowledge_base": settings.knowledge_base,
            "timestamp": datetime.now(TZ).isoformat(timespec="seconds"),
        }
    )
