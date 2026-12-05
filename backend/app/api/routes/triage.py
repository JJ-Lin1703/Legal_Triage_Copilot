"""智能分诊：选项、样本与审查报告。"""

from fastapi import APIRouter

from app.data.duties import (
    DUTY_LAYERS,
    FORESEEABILITY_OPTIONS,
    LOSS_TYPES,
    REVIEW_STEPS,
    SCENARIO_THRESHOLDS,
    SCENARIO_WEIGHTS,
    SCENARIOS,
    TECH_MEASURES,
)
from app.schemas.common import ApiResponse
from app.schemas.triage import TriageDraftOptions, TriageReport, TriageRequest
from app.services import triage_engine

router = APIRouter()


@router.get("/options", response_model=ApiResponse[TriageDraftOptions], summary="审查向导选项")
def options() -> ApiResponse[TriageDraftOptions]:
    data = TriageDraftOptions(
        scenarios=SCENARIOS,
        loss_types=LOSS_TYPES,
        foreseeability_options=FORESEEABILITY_OPTIONS,
        duty_layers=DUTY_LAYERS,
        tech_measures=TECH_MEASURES,
        review_steps=REVIEW_STEPS,
        scenario_thresholds=SCENARIO_THRESHOLDS,
        scenario_weights=SCENARIO_WEIGHTS,
    )
    return ApiResponse(data=data)


@router.get("/sample", response_model=ApiResponse[dict], summary="首案样本输入")
def sample() -> ApiResponse[dict]:
    return ApiResponse(
        data={
            "case_name": "杭州首案回溯 · 高校报考信息查询",
            "scenario": "education",
            "loss_type": "pure_economic",
            "loss_amount": 48000,
            "loss_description": (
                "用户就目标院校专业分数线与调剂政策向某生成式 AI 服务提问，模型输出与官方公布信息不符，"
                "用户据以放弃其他志愿填报并产生择校与复读等间接支出。"
            ),
            "statutory_ids": ["art4_5", "art10", "art9"],
            "contract": {
                "accuracy_notice": True,
                "risk_warning": False,
                "liability_limit": True,
                "service_commitment": False,
            },
            "tech": {
                "retrieval_augmented": False,
                "source_citation": False,
                "confidence_signal": True,
                "human_review": False,
                "fact_check": False,
                "prominent_disclaimer": False,
                "content_label": True,
                "red_team": False,
            },
            "reliance": {
                "user_relied": True,
                "verification_possible": True,
                "prompted": "general",
            },
            "causation": {"foreseeability": "high", "intervening_factor": False},
            "notes": "样本用于呈现四步审查流程，事实要素作简化处理。",
        }
    )


@router.post("/analyze", response_model=ApiResponse[TriageReport], summary="生成过错审查报告")
def analyze(payload: TriageRequest) -> ApiResponse[TriageReport]:
    report = triage_engine.analyze(payload)
    return ApiResponse(data=report, message="审查完成")
