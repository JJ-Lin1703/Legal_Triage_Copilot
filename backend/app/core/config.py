"""应用配置。

所有配置均以常量形式集中管理，便于后续接入外部检索服务或持久化存储时平滑替换。
"""

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Legal Triage Copilot API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api"
    description: str = (
        "AI 幻觉致纯粹经济损失的平台过错认定辅助工具："
        "三层注意义务模型 + 四步审查框架 + RAG 式知识检索。"
    )
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
    framework_version: str = "v1.0 · 教义学审查引擎"
    knowledge_base: str = "field-weighted"


settings = Settings()
