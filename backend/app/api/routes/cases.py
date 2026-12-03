"""案例库接口。"""

from fastapi import APIRouter, HTTPException

from app.data.cases import CASE_SAMPLES, FEATURED_CASE
from app.schemas.common import ApiResponse

router = APIRouter()


@router.get("", response_model=ApiResponse[dict], summary="案例列表")
def list_cases() -> ApiResponse[dict]:
    return ApiResponse(data={"featured": FEATURED_CASE, "samples": CASE_SAMPLES})


@router.get("/{case_id}", response_model=ApiResponse[dict], summary="案例详情")
def case_detail(case_id: str) -> ApiResponse[dict]:
    if case_id == FEATURED_CASE["id"]:
        return ApiResponse(data=FEATURED_CASE)
    for sample in CASE_SAMPLES:
        if sample["id"] == case_id:
            return ApiResponse(data=sample)
    raise HTTPException(status_code=404, detail="案例不存在")
