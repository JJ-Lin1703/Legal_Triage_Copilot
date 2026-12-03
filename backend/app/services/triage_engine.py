"""平台过错审查引擎。

将「三层注意义务 + 四步审查框架」实现为确定性的规则模型：
输入结构化案件要素，输出可逐项核验的审查报告（含结论、维度指标、
义务矩阵、要素清单、推理轨迹与规范引用）。
"""

from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from app.core.config import settings
from app.data.duties import (
    DUTY_LAYERS,
    FORESEEABILITY_OPTIONS,
    LOSS_TYPES,
    SCENARIO_THRESHOLDS,
    SCENARIO_WEIGHTS,
    SCENARIOS,
    TECH_MEASURES,
)
from app.data.knowledge import DOC_INDEX
from app.data.project import PROJECT_OVERVIEW
from app.schemas.triage import TriageRequest
from app.services.knowledge_index import get_citation

TZ = timezone(timedelta(hours=8))

STATUTORY_ITEMS: dict[str, dict[str, Any]] = {
    item["id"]: item for item in DUTY_LAYERS[0]["items"]
}
CONTRACT_ITEMS: dict[str, dict[str, Any]] = {
    item["id"]: item for item in DUTY_LAYERS[1]["items"]
}
TECH_ITEMS: dict[str, dict[str, Any]] = {item["id"]: item for item in TECH_MEASURES}

SCENARIO_NAMES = {item["id"]: item["name"] for item in SCENARIOS}
LOSS_NAMES = {item["id"]: item["name"] for item in LOSS_TYPES}
FORESEE_NAMES = {item["id"]: item["name"] for item in FORESEEABILITY_OPTIONS}

STEP_LABELS = {
    "loss": "损失类型甄别",
    "duty": "义务来源识别",
    "breach": "违反判断",
    "causation": "因果与可预见性过滤",
}


def _clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


def _report_id() -> str:
    return f"LTC-{datetime.now(TZ).strftime('%Y%m%d')}-{secrets.token_hex(2).upper()}"


def _checklist_item(
    item_id: str,
    step: str,
    item: str,
    status: str,
    note: str,
    basis: str,
) -> dict[str, Any]:
    return {
        "id": item_id,
        "step": step,
        "step_label": STEP_LABELS[step],
        "item": item,
        "status": status,
        "note": note,
        "basis": basis,
    }


def analyze(payload: TriageRequest) -> dict[str, Any]:
    scenario = payload.scenario
    loss_type = payload.loss_type
    statutory_ids = payload.statutory_ids
    statutory_items = [STATUTORY_ITEMS[item_id] for item_id in statutory_ids]
    protective = [item for item in statutory_items if item["nature"] == "protective"]
    managerial = [item for item in statutory_items if item["nature"] != "protective"]

    contract = payload.contract
    tech = payload.tech
    reliance = payload.reliance
    causation_info = payload.causation

    adopted_tech = {measure_id: bool(getattr(tech, measure_id)) for measure_id in TECH_ITEMS}
    contract_flags = {
        "accuracy_notice": contract.accuracy_notice,
        "risk_warning": contract.risk_warning,
        "liability_limit": contract.liability_limit,
        "service_commitment": contract.service_commitment,
    }

    # ---------------- 第一步：损失类型 ----------------
    loss_strength = {"pure_economic": 42, "mixed": 62, "rights_infringement": 88}[loss_type]
    loss_stance = {
        "pure_economic": "弱保护 · 须独立证成",
        "mixed": "分层评价 · 分别处理",
        "rights_infringement": "强保护 · 可初步推定",
    }[loss_type]

    # ---------------- 第二步：义务锚定 ----------------
    if protective:
        base_anchor = max(item["convertibility"] for item in protective) * 100
    elif statutory_items:
        base_anchor = 28.0
    else:
        base_anchor = 0.0

    contract_bonus = (
        (14 if contract.risk_warning else 0)
        + (8 if contract.accuracy_notice else 0)
        + (10 if contract.service_commitment else 0)
    )
    anchor = base_anchor + contract_bonus
    if loss_type != "pure_economic":
        anchor = max(anchor, 72)
    anchor_score = round(_clamp(anchor))

    # ---------------- 第三步：违反判断 ----------------
    weights = SCENARIO_WEIGHTS[scenario]
    tech_score = sum(weight for measure_id, weight in weights.items() if adopted_tech[measure_id])
    threshold = SCENARIO_THRESHOLDS[scenario] + (0.08 if contract.service_commitment else 0)
    threshold = min(threshold, 0.90)

    prompt_factor = 0.0
    if adopted_tech["prominent_disclaimer"] or reliance.prompted == "prominent":
        prompt_factor = 1.0
    elif reliance.prompted == "general":
        prompt_factor = 0.5

    compliance = 0.75 * min(1.0, tech_score / threshold) + 0.25 * prompt_factor
    violation_score = round((1 - compliance) * 100)
    if tech_score >= threshold and prompt_factor >= 0.5:
        violation_score = min(violation_score, 18)

    coverage = round(tech_score * 100)
    threshold_pct = round(threshold * 100)
    gaps = [measure for measure in TECH_MEASURES if not adopted_tech[measure["id"]]]

    # ---------------- 第四步：因果过滤 ----------------
    foresee_factor = {"high": 0.95, "medium": 0.70, "low": 0.35}[causation_info.foreseeability]
    cause_factor = 1.0
    if not reliance.user_relied:
        cause_factor *= 0.40
    if reliance.verification_possible:
        cause_factor *= 0.90
    if prompt_factor >= 1.0:
        cause_factor *= 0.82
    if causation_info.intervening_factor:
        cause_factor *= 0.62
    causation_score = round(_clamp(foresee_factor * cause_factor * 100, 12, 96))

    # ---------------- 综合判断 ----------------
    if loss_type == "pure_economic":
        fault = 0.32 * anchor_score + 0.40 * violation_score + 0.28 * causation_score
        established_line, doubt_line = 64, 48
    elif loss_type == "mixed":
        fault = 0.26 * anchor_score + 0.42 * violation_score + 0.32 * causation_score
        established_line, doubt_line = 62, 46
    else:
        fault = 0.15 * anchor_score + 0.50 * violation_score + 0.35 * causation_score
        established_line, doubt_line = 58, 42

    fault = round(_clamp(fault))
    if loss_type == "pure_economic" and anchor_score < 35:
        code = "not_established" if fault < established_line - 6 else "doubting"
    elif fault >= established_line:
        code = "established"
    elif fault >= doubt_line:
        code = "doubting"
    else:
        code = "not_established"

    verdict_map = {
        "established": {
            "label": "过错成立",
            "tone": "fault",
            "summary": (
                f"平台可援引的注意义务已获锚定（强度 {anchor_score}），现有技术措施覆盖 {coverage}%，"
                f"未达到场景阈值 {threshold_pct}%，且违反义务与损失之间具有可预见关联，"
                "倾向认定平台过错成立。"
            ),
        },
        "doubting": {
            "label": "过错存疑",
            "tone": "doubt",
            "summary": (
                f"义务锚定强度为 {anchor_score}，违反程度为 {violation_score}，因果关联为 {causation_score}，"
                "部分要件仍有待补强，现有事实尚不足以形成确定结论，建议补充技术措施证据与用户信赖事实。"
            ),
        },
        "not_established": {
            "label": "过错不成立",
            "tone": "clear",
            "summary": (
                f"未能证成平台对避免该特定损失负有可转化的注意义务（锚定强度 {anchor_score}），"
                f"或其所采取的措施已与场景风险基本匹配（覆盖 {coverage}%），倾向认定过错不成立。"
            ),
        },
    }
    verdict = verdict_map[code]
    confidence = 60
    confidence += min(12, len(statutory_items) * 3)
    confidence += 6 if (contract.risk_warning or contract.accuracy_notice) else 0
    confidence += 6 if payload.loss_amount else 0
    confidence += 4 if payload.loss_description else 0
    confidence -= 6 if anchor_score < 35 else 0
    confidence = int(_clamp(confidence, 55, 93))

    # ---------------- 维度指标 ----------------
    if anchor_score >= 70:
        duty_stance = "义务锚点清晰"
    elif anchor_score >= 45:
        duty_stance = "义务锚点一般"
    elif anchor_score > 0:
        duty_stance = "义务锚点薄弱"
    else:
        duty_stance = "未锚定义务"

    dimensions = [
        {
            "key": "loss",
            "label": "损失甄别",
            "value": loss_strength,
            "stance": loss_stance,
            "note": {
                "pure_economic": "损失不含人身损害或绝对权侵害，不能由损害结果直接推定过错。",
                "mixed": "权益侵害与后续经济波动并存，应先分层再判断证明重心。",
                "rights_infringement": "存在现实权益侵害，过错可初步推定，平台须反证已尽注意义务。",
            }[loss_type],
        },
        {
            "key": "duty",
            "label": "义务锚定",
            "value": anchor_score,
            "stance": duty_stance,
            "note": (
                f"识别保护性规范 {len(protective)} 条、管理性/基础规范 {len(managerial)} 条，"
                f"合同条款贡献 {contract_bonus} 分。"
            ),
        },
        {
            "key": "breach",
            "label": "违反程度",
            "value": violation_score,
            "stance": (
                "违反程度较高" if violation_score >= 65 else "部分未达标" if violation_score >= 35 else "基本达标"
            ),
            "note": (
                f"技术措施覆盖 {coverage}%，场景阈值 {threshold_pct}%；"
                f"缺口 {'、'.join(item['name'] for item in gaps) if gaps else '无'}。"
            ),
        },
        {
            "key": "causation",
            "label": "因果关联",
            "value": causation_score,
            "stance": (
                "因果关联较强" if causation_score >= 70 else "因果关联一般" if causation_score >= 45 else "因果关联薄弱"
            ),
            "note": (
                f"可预见性：{FORESEE_NAMES[causation_info.foreseeability]}；"
                f"用户信赖：{'已证明' if reliance.user_relied else '未证明'}；"
                f"介入因素：{'存在' if causation_info.intervening_factor else '未发现'}。"
            ),
        },
    ]

    # ---------------- 义务矩阵 ----------------
    duty_matrix: list[dict[str, Any]] = []
    for item in statutory_items:
        duty_matrix.append(
            {
                "id": item["id"],
                "layer": "statutory",
                "layer_name": "法定作为义务",
                "code": item["code"],
                "title": item["title"],
                "nature_label": item["nature_label"],
                "convertibility": round(item["convertibility"], 2),
                "converted": item["nature"] == "protective",
                "invoked": True,
                "note": item["note"],
            }
        )
    for item in CONTRACT_ITEMS.values():
        invoked = contract_flags[item["id"]]
        duty_matrix.append(
            {
                "id": item["id"],
                "layer": "contract",
                "layer_name": "合同义务转介",
                "code": item["code"],
                "title": item["title"],
                "nature_label": item["nature_label"],
                "convertibility": round(item["convertibility"], 2),
                "converted": invoked and item["id"] in {"accuracy_notice", "risk_warning", "service_commitment"},
                "invoked": invoked,
                "note": item["note"] if invoked else "本案用户协议中未识别到该条款。",
            }
        )

    # ---------------- 要素清单 ----------------
    checklist: list[dict[str, Any]] = [
        _checklist_item(
            "L-01",
            "loss",
            "损失类型是否被准确识别",
            "satisfied" if loss_type != "mixed" else "partial",
            f"已识别为「{LOSS_NAMES[loss_type]}」。",
            "《民法典》第 1165 条第 1 款",
        ),
        _checklist_item(
            "L-02",
            "loss",
            "损失范围与数额是否可确定",
            "satisfied" if (payload.loss_amount and payload.loss_description) else "partial" if payload.loss_amount else "missing",
            "已记录损失数额与事实描述，可支撑可赔性判断。" if payload.loss_amount else "尚未记录损失数额，建议补充以确定责任范围。",
            "纯粹经济损失的可赔性限制",
        ),
        _checklist_item(
            "L-03",
            "loss",
            "场景风险等级是否校准",
            "satisfied",
            f"场景「{SCENARIO_NAMES[scenario]}」已纳入技术阈值与义务强度评估。",
            "场景化过错认定标准",
        ),
        _checklist_item(
            "D-01",
            "duty",
            "是否完成保护性规范与管理性规范的甄别",
            "satisfied" if protective else "missing",
            (
                f"已识别保护性规范：{'、'.join(item['code'] for item in protective)}。"
                if protective
                else "未锚定保护性规范，纯粹经济损失场景下将导致义务来源缺失。"
            ),
            "《暂行办法》第 4 条第（五）项、第 10 条",
        ),
        _checklist_item(
            "D-02",
            "duty",
            "是否剥离不能转化的管理性规范",
            "partial" if any(item["id"] == "art9" for item in statutory_items) else "satisfied",
            (
                "已援引第 9 条，但该条以管理性规范为主，须限缩其侵权法效力。"
                if any(item["id"] == "art9" for item in statutory_items)
                else "未将管理性规范直接作为过错依据。"
            ),
            "规范性质甄别理论",
        ),
        _checklist_item(
            "D-03",
            "duty",
            "合同条款是否经效力审查并可转介",
            "satisfied" if (contract.risk_warning or contract.accuracy_notice) else "partial" if contract.liability_limit else "missing",
            (
                "风险告知 / 准确性提示条款可作为信赖合理性判断要素。"
                if (contract.risk_warning or contract.accuracy_notice)
                else "未识别到可转介的提示条款，仅有责任限制约定不足以阻却过错。"
            ),
            "《民法典》第 496—497 条、第 506 条",
        ),
        _checklist_item(
            "D-04",
            "duty",
            "技术可行性边界是否校准",
            "satisfied" if len([m for m, v in adopted_tech.items() if v]) >= 3 else "partial" if any(adopted_tech.values()) else "missing",
            f"当前记录技术措施 {len([m for m, v in adopted_tech.items() if v])} 项，场景阈值 {threshold_pct}%。",
            f"场景「{SCENARIO_NAMES[scenario]}」技术基准",
        ),
        _checklist_item(
            "D-05",
            "duty",
            "是否存在加重义务的特别承诺",
            "satisfied",
            (
                "存在可靠性特别承诺，注意义务标准相应提高。"
                if contract.service_commitment
                else "未发现超出一般水平的可靠性承诺。"
            ),
            "合同义务转介理论",
        ),
        _checklist_item(
            "B-01",
            "breach",
            "是否履行显著提示说明义务",
            "satisfied" if prompt_factor >= 1.0 else "partial" if prompt_factor > 0 else "missing",
            (
                "已在交互界面以显著方式提示幻觉风险。"
                if prompt_factor >= 1.0
                else "仅在用户协议中作一般性提示，显著性不足。"
                if prompt_factor > 0
                else "未体现显著提示说明义务的履行。"
            ),
            "杭州首案 · 显著提示说明义务",
        ),
        _checklist_item(
            "B-02",
            "breach",
            "准确性保障措施是否达到场景阈值",
            "satisfied" if tech_score >= threshold else "partial" if tech_score >= threshold * 0.75 else "missing",
            f"措施加权覆盖 {coverage}%，场景阈值 {threshold_pct}%。",
            f"《暂行办法》第 4 条第（五）项 · {SCENARIO_NAMES[scenario]}",
        ),
        _checklist_item(
            "B-03",
            "breach",
            "事实性内容是否设置核查或人工复核",
            "satisfied" if (tech.fact_check and tech.human_review) else "partial" if (tech.fact_check or tech.human_review) else "missing",
            (
                "已建立事实核查与人工复核的组合机制。"
                if (tech.fact_check and tech.human_review)
                else "事实核查与人工复核机制不完整。"
                if (tech.fact_check or tech.human_review)
                else "未设置针对事实性输出的核查或复核机制。"
            ),
            "技术可行性清单 · 措施 04、05",
        ),
        _checklist_item(
            "B-04",
            "breach",
            "生成内容标识义务是否履行",
            "satisfied" if tech.content_label else "partial",
            "已履行内容标识义务。" if tech.content_label else "未记录标识措施；该缺失不单独成立过错，但可作辅助证据。",
            "《暂行办法》第 12 条",
        ),
        _checklist_item(
            "B-05",
            "breach",
            "技术措施是否与场景风险相匹配",
            "satisfied" if tech_score >= threshold else "partial" if tech_score >= threshold * 0.75 else "missing",
            f"场景风险「{SCENARIO_NAMES[scenario]}」，控制能力与义务强度需成比例。",
            "合理控制能力边界",
        ),
        _checklist_item(
            "C-01",
            "causation",
            "用户信赖是否具有合理性",
            "missing" if not reliance.user_relied else "partial" if prompt_factor >= 1.0 else "satisfied",
            (
                "未证明用户实际信赖生成内容。"
                if not reliance.user_relied
                else "平台已显著提示风险，信赖合理性相应减弱。"
                if prompt_factor >= 1.0
                else "平台提示不足，用户信赖具有合理性。"
            ),
            "因果关系的信赖基础",
        ),
        _checklist_item(
            "C-02",
            "causation",
            "损害是否处于可预见范围",
            "satisfied" if causation_info.foreseeability == "high" else "partial" if causation_info.foreseeability == "medium" else "missing",
            f"可预见性评价：{FORESEE_NAMES[causation_info.foreseeability]}。",
            "可预见性规则",
        ),
        _checklist_item(
            "C-03",
            "causation",
            "是否存在中断因果的介入因素",
            "missing" if causation_info.intervening_factor else "satisfied",
            "存在第三人行为或用户自身重大过失等介入因素，因果链条被削弱。" if causation_info.intervening_factor else "未发现中断因果的介入因素。",
            "因果关系中断理论",
        ),
        _checklist_item(
            "C-04",
            "causation",
            "是否完成因果强度过滤",
            "satisfied" if causation_score >= 70 else "partial" if causation_score >= 45 else "missing",
            f"综合可预见性、信赖合理性与介入因素，因果关联强度为 {causation_score}。",
            "四步审查框架 · 第四步",
        ),
    ]
    checklist_summary = {
        "satisfied": sum(1 for item in checklist if item["status"] == "satisfied"),
        "partial": sum(1 for item in checklist if item["status"] == "partial"),
        "missing": sum(1 for item in checklist if item["status"] == "missing"),
    }

    # ---------------- 推理轨迹 ----------------
    reasoning = [
        {
            "step": "loss",
            "index": "01",
            "title": "损失类型甄别",
            "text": (
                f"本案损害被识别为「{LOSS_NAMES[loss_type]}」。"
                + (
                    "纯粹经济损失在我国法上受弱保护，可赔性不能由权益受损直接推定，证明重心移转至注意义务违反。"
                    if loss_type == "pure_economic"
                    else "存在现实权益侵害，可初步推定过错，但仍须审查平台是否已尽注意义务。"
                    if loss_type == "rights_infringement"
                    else "权益侵害与经济损失并存，须先分层再分别确定证明重心。"
                )
            ),
            "conclusion": f"证明重心：{'独立证成注意义务违反' if loss_type != 'rights_infringement' else '平台反证已尽注意义务'}",
        },
        {
            "step": "duty",
            "index": "02",
            "title": "义务来源识别",
            "text": (
                f"共援引 {len(statutory_items)} 条法定规范，其中保护性规范 {len(protective)} 条、"
                f"管理性/基础规范 {len(managerial)} 条；合同条款 {sum(contract_flags.values())} 项。"
                + (
                    "义务锚点由保护性规范与技术可行性边界共同支撑，锚定强度较高。"
                    if anchor_score >= 70
                    else "义务锚点依赖有限的规范来源，需谨防将管理性规范直接转化为侵权义务。"
                    if anchor_score >= 35
                    else "当前义务来源不足以锚定平台对特定损失的注意义务。"
                )
            ),
            "conclusion": f"义务锚定强度 {anchor_score}/100 · {duty_stance}",
        },
        {
            "step": "breach",
            "index": "03",
            "title": "违反判断",
            "text": (
                f"场景「{SCENARIO_NAMES[scenario]}」对应技术阈值 {threshold_pct}%，"
                f"平台措施加权覆盖 {coverage}%。"
                + (
                    f"主要缺口为：{'、'.join(item['name'] for item in gaps[:4])}。"
                    if gaps
                    else "已覆盖全部基础技术措施。"
                )
                + ("显著提示说明义务未在交互界面体现。" if prompt_factor == 0 else "提示说明的显著性已纳入评价。")
            ),
            "conclusion": f"违反程度 {violation_score}/100 · {dimensions[2]['stance']}",
        },
        {
            "step": "causation",
            "index": "04",
            "title": "因果与可预见性过滤",
            "text": (
                f"可预见性为「{FORESEE_NAMES[causation_info.foreseeability]}」，"
                f"用户信赖{'已证明' if reliance.user_relied else '未获证明'}，"
                f"核实条件{'具备' if reliance.verification_possible else '不具备'}，"
                f"介入因素{'存在' if causation_info.intervening_factor else '未发现'}。"
                "上述因素共同决定责任范围，避免「有义务违反即赔偿」的简单化。"
            ),
            "conclusion": f"因果关联 {causation_score}/100 · {dimensions[3]['stance']}",
        },
    ]

    # ---------------- 规范引用 ----------------
    citation_ids: list[str] = [item["citation_id"] for item in statutory_items]
    citation_ids.append("case-hangzhou")
    if any(contract_flags.values()):
        citation_ids.append("contract-transfer")
    if any(adopted_tech.values()):
        citation_ids.append("tech-rag")
    citation_ids.append("pure-economic-doctrine")

    citations = []
    for doc_id in dict.fromkeys(citation_ids):
        if doc_id in DOC_INDEX:
            citation = get_citation(doc_id)
            if citation:
                citations.append(citation)

    # ---------------- 风险提示 ----------------
    risk_notes: list[str] = []
    if loss_type == "pure_economic":
        risk_notes.append("纯粹经济损失原则上受弱保护，须独立证成平台对避免该特定损失负有注意义务，不能由损害结果倒推过错。")
    if any(item["id"] == "art9" for item in statutory_items):
        risk_notes.append("《暂行办法》第 9 条以管理性规范为主，直接援引其认定民事过错存在规范性质误判风险。")
    if contract.liability_limit:
        risk_notes.append("责任限制条款不能免除因故意或重大过失造成财产损失的责任，须结合《民法典》第 506 条审查其效力。")
    if prompt_factor == 0:
        risk_notes.append("首案确立的「显著提示说明义务」尚未体现；仅将风险提示置于用户协议，通常不足以阻却信赖的合理性。")
    if contract.service_commitment and tech_score < threshold:
        risk_notes.append("平台作出可靠性特别承诺，注意义务标准随之提高；现有技术措施与承诺水平不匹配，将放大过错风险。")
    if reliance.verification_possible and reliance.user_relied and causation_info.intervening_factor:
        risk_notes.append("用户具备核实条件且存在介入因素，可斟酌适用与有过失规则，相应减轻平台责任。")
    if not reliance.user_relied:
        risk_notes.append("未能证明用户实际信赖生成内容时，因果链条难以建立，平台责任基础显著削弱。")
    if not risk_notes:
        risk_notes.append("本案未触发显著的风险提示项，但仍应结合具体证据审查技术措施的实际执行情况。")

    return {
        "report_id": _report_id(),
        "generated_at": datetime.now(TZ).isoformat(timespec="seconds"),
        "case_name": payload.case_name or "未命名审查",
        "framework_version": settings.framework_version,
        "verdict": {
            "code": code,
            "label": verdict["label"],
            "summary": verdict["summary"],
            "confidence": confidence,
            "tone": verdict["tone"],
        },
        "dimensions": dimensions,
        "duty_matrix": duty_matrix,
        "tech_coverage": {
            "score": coverage,
            "threshold": threshold_pct,
            "gaps": [
                {
                    "id": measure["id"],
                    "name": measure["name"],
                    "weight": round(weights.get(measure["id"], measure["weight"]) * 100, 1),
                    "adopted": adopted_tech[measure["id"]],
                }
                for measure in TECH_MEASURES
            ],
        },
        "checklist": checklist,
        "checklist_summary": checklist_summary,
        "reasoning": reasoning,
        "citations": citations,
        "risk_notes": risk_notes,
        "disclaimer": PROJECT_OVERVIEW["disclaimer"],
    }
