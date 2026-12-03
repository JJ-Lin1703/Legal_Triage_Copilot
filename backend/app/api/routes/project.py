"""项目概览与研究框架。"""

from fastapi import APIRouter

from app.data.duties import DUTY_LAYERS, REVIEW_STEPS
from app.data.project import PROJECT_OVERVIEW
from app.schemas.common import ApiResponse

router = APIRouter()


@router.get("/overview", response_model=ApiResponse[dict], summary="项目概览")
def overview() -> ApiResponse[dict]:
    return ApiResponse(data=PROJECT_OVERVIEW)


@router.get("/framework", response_model=ApiResponse[dict], summary="三层义务与四步框架")
def framework() -> ApiResponse[dict]:
    return ApiResponse(data={"layers": DUTY_LAYERS, "steps": REVIEW_STEPS})
