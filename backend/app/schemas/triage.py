"""审查请求与报告的数据契约。"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

ScenarioId = Literal["education", "medical", "finance", "legal", "general"]
LossTypeId = Literal["pure_economic", "rights_infringement", "mixed"]
PromptLevel = Literal["none", "general", "prominent"]
ForeseeabilityLevel = Literal["high", "medium", "low"]

VALID_STATUTORY_IDS = {"art4_5", "art9", "art10", "art12", "civil1165"}


class ContractSelection(BaseModel):
    accuracy_notice: bool = False
    risk_warning: bool = False
    liability_limit: bool = False
    service_commitment: bool = False


class TechSelection(BaseModel):
    retrieval_augmented: bool = False
    source_citation: bool = False
    confidence_signal: bool = False
    human_review: bool = False
    fact_check: bool = False
    prominent_disclaimer: bool = False
    content_label: bool = False
    red_team: bool = False


class RelianceInfo(BaseModel):
    user_relied: bool = True
    verification_possible: bool = True
    prompted: PromptLevel = "none"


class CausationInfo(BaseModel):
    foreseeability: ForeseeabilityLevel = "medium"
    intervening_factor: bool = False


class TriageRequest(BaseModel):
    case_name: str = Field(default="未命名审查", max_length=80)
    scenario: ScenarioId = "education"
    loss_type: LossTypeId = "pure_economic"
    loss_amount: float | None = Field(default=None, ge=0, le=100_000_000)
    loss_description: str = Field(default="", max_length=600)
    statutory_ids: list[str] = Field(default_factory=list)
    contract: ContractSelection = Field(default_factory=ContractSelection)
    tech: TechSelection = Field(default_factory=TechSelection)
    reliance: RelianceInfo = Field(default_factory=RelianceInfo)
    causation: CausationInfo = Field(default_factory=CausationInfo)
    notes: str = Field(default="", max_length=1000)

    @field_validator("statutory_ids")
    @classmethod
    def _check_statutory_ids(cls, value: list[str]) -> list[str]:
        unknown = [item for item in value if item not in VALID_STATUTORY_IDS]
        if unknown:
            raise ValueError(f"未知的法定条款标识：{', '.join(unknown)}")
        # 去重并保持顺序
        return list(dict.fromkeys(value))


class Verdict(BaseModel):
    code: Literal["established", "doubting", "not_established"]
    label: str
    summary: str
    confidence: int
    tone: Literal["fault", "doubt", "clear"]


class DimensionScore(BaseModel):
    key: str
    label: str
    value: int
    stance: str
    note: str


class DutyRow(BaseModel):
    id: str
    layer: str
    layer_name: str
    code: str
    title: str
    nature_label: str
    convertibility: float
    converted: bool
    invoked: bool
    note: str


class ChecklistItem(BaseModel):
    id: str
    step: Literal["loss", "duty", "breach", "causation"]
    step_label: str
    item: str
    status: Literal["satisfied", "partial", "missing"]
    note: str
    basis: str


class ReasoningStep(BaseModel):
    step: str
    index: str
    title: str
    text: str
    conclusion: str


class Citation(BaseModel):
    id: str
    title: str
    source: str
    category: str
    snippet: str


class TechGap(BaseModel):
    id: str
    name: str
    weight: float
    adopted: bool


class TriageReport(BaseModel):
    report_id: str
    generated_at: str
    case_name: str
    framework_version: str
    verdict: Verdict
    dimensions: list[DimensionScore]
    duty_matrix: list[DutyRow]
    tech_coverage: dict[str, float | list[TechGap]]
    checklist: list[ChecklistItem]
    checklist_summary: dict[str, int]
    reasoning: list[ReasoningStep]
    citations: list[Citation]
    risk_notes: list[str]
    disclaimer: str


class TriageDraftOptions(BaseModel):
    """前端向导所需的全部选项数据。"""

    scenarios: list[dict]
    loss_types: list[dict]
    foreseeability_options: list[dict]
    duty_layers: list[dict]
    tech_measures: list[dict]
    review_steps: list[dict]
    scenario_thresholds: dict[str, float]
    scenario_weights: dict[str, dict[str, float]]
