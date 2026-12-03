"""通用响应结构。"""

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """统一接口响应壳，便于前端做一致化处理。"""

    success: bool = True
    data: T
    message: str = "ok"
