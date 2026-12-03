"""API 路由聚合。"""

from fastapi import APIRouter

from app.api.routes import cases, health, knowledge, project, triage

api_router = APIRouter()
api_router.include_router(health.router, tags=["系统"])
api_router.include_router(project.router, prefix="/project", tags=["项目"])
api_router.include_router(triage.router, prefix="/triage", tags=["智能分诊"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["知识库"])
api_router.include_router(cases.router, prefix="/cases", tags=["案例"])
