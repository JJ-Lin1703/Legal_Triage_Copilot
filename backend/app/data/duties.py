"""静态法学知识数据：三层注意义务模型、技术措施与审查配置。

数据服务于「Legal Triage Copilot」演示：不连接数据库，所有内容以
结构化常量维护，既可被 API 直接读取，也可作为前端渲染的单一事实来源。
"""

from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------------------
# 三层注意义务模型
# ---------------------------------------------------------------------------

DUTY_LAYERS: list[dict[str, Any]] = [
    {
        "id": "statutory",
        "index": "壹",
        "name": "法定作为义务",
        "subtitle": "规范性质甄别",
        "question": "义务从哪里来？",
        "summary": (
            "对《生成式人工智能服务管理暂行办法》中的公法义务作保护性规范与管理性规范的区分，"
            "避免将行政合规瑕疵直接等同于民事侵权过错。"
        ),
        "conversion": 0.62,
        "conversion_label": "中等转化强度",
        "principle": "保护性规范方可转化；管理性规范原则上仅作间接证据。",
        "items": [
            {
                "id": "art4_5",
                "code": "第 4 条第（五）项",
                "title": "透明度与准确可靠性提升义务",
                "nature": "protective",
                "nature_label": "保护性规范",
                "convertibility": 0.72,
                "summary": "基于服务类型特点，采取有效措施提升透明度，提高生成内容的准确性和可靠性。",
                "note": "属目的性、原则性规定，须结合具体场景具体化为可执行措施；不得仅凭本条径行认定过错。",
                "citation_id": "genai-4-5",
            },
            {
                "id": "art9",
                "code": "第 9 条",
                "title": "网络信息内容生产者责任",
                "nature": "managerial",
                "nature_label": "管理性规范为主",
                "convertibility": 0.34,
                "summary": "提供者依法承担网络信息内容生产者责任，履行网络信息安全义务。",
                "note": "旨在维护内容管理秩序；除涉及个人信息权益等保护性内容外，一般不直接转化为侵权法上的作为义务。",
                "citation_id": "genai-9",
            },
            {
                "id": "art10",
                "code": "第 10 条",
                "title": "适用场景告知与理性使用指导义务",
                "nature": "protective",
                "nature_label": "保护性规范",
                "convertibility": 0.66,
                "summary": "明确并公开适用人群、场合、用途，指导使用者科学理性认识和使用生成式人工智能服务。",
                "note": "对高风险、事实性场景的用途限定与风险告知，可构成注意义务的规范来源。",
                "citation_id": "genai-10",
            },
            {
                "id": "art12",
                "code": "第 12 条",
                "title": "生成内容标识义务",
                "nature": "managerial",
                "nature_label": "管理性规范（间接证据）",
                "convertibility": 0.44,
                "summary": "按照《互联网信息服务深度合成管理规定》对图片、视频等生成内容进行标识。",
                "note": "标识缺失通常不单独成立侵权过错，但可作为平台预见与控制能力的间接证据。",
                "citation_id": "genai-12",
            },
            {
                "id": "civil1165",
                "code": "《民法典》第 1165 条第 1 款",
                "title": "一般过错责任原则",
                "nature": "framework",
                "nature_label": "责任基础规范",
                "convertibility": 0.50,
                "summary": "行为人因过错侵害他人民事权益造成损害的，应当承担侵权责任。",
                "note": "本身不创设具体作为义务，须与具体义务来源结合，完成违反注意义务的实质证成。",
                "citation_id": "civil-1165",
            },
        ],
    },
    {
        "id": "contract",
        "index": "贰",
        "name": "合同义务转介",
        "subtitle": "用户协议与先合同说明",
        "question": "哪些约定能进入侵权评价？",
        "summary": (
            "考察准确性提示、风险告知、责任限制等条款在何条件下可作为侵权法注意义务的判断要素，"
            "并协调格式条款效力与侵权评价。"
        ),
        "conversion": 0.74,
        "conversion_label": "较高转化强度",
        "principle": "提示须显著、内容须具体；责任限制条款不得免除故意与重大过失责任。",
        "items": [
            {
                "id": "accuracy_notice",
                "code": "条款 A",
                "title": "准确性提示条款",
                "nature": "protective",
                "nature_label": "可转介条款",
                "convertibility": 0.68,
                "summary": "用户协议中声明生成内容可能存在错误、仅供参考，不构成专业意见。",
                "note": "提示是否显著、是否针对具体风险，决定其能否阻却信赖的合理性。",
                "citation_id": "contract-transfer",
            },
            {
                "id": "risk_warning",
                "code": "条款 B",
                "title": "幻觉风险告知条款",
                "nature": "protective",
                "nature_label": "可转介条款",
                "convertibility": 0.72,
                "summary": "对生成式模型可能输出与事实不符内容的风险作具体说明。",
                "note": "具体风险告知可提升用户核实意识；泛化免责声明不能当然免除注意义务。",
                "citation_id": "contract-transfer",
            },
            {
                "id": "liability_limit",
                "code": "条款 C",
                "title": "责任限制条款",
                "nature": "managerial",
                "nature_label": "效力受限条款",
                "convertibility": 0.30,
                "summary": "约定平台不对生成内容的准确性承担责任或限制赔偿范围。",
                "note": "依《民法典》第 506 条，造成人身损害或因故意、重大过失造成财产损失的免责条款无效。",
                "citation_id": "civil-506",
            },
            {
                "id": "service_commitment",
                "code": "条款 D",
                "title": "可靠性特别承诺",
                "nature": "aggravating",
                "nature_label": "加重义务条款",
                "convertibility": 0.82,
                "summary": "平台对外承诺实时核验、权威来源或专业级准确率。",
                "note": "特别承诺抬高相对人信赖的合理性，并相应提高注意义务标准与技术可行性要求。",
                "citation_id": "contract-transfer",
            },
        ],
    },
    {
        "id": "technical",
        "index": "叁",
        "name": "技术可行性边界",
        "subtitle": "现有技术水平与合理控制能力",
        "question": "义务的合理边界在哪里？",
        "summary": (
            "以「现有技术水平」与「合理控制能力」为尺度，评估检索增强、置信度提示、"
            "事实核查触发人工复核等措施的成本与效果，防止技术中立架空基本注意义务。"
        ),
        "conversion": 0.70,
        "conversion_label": "场景化校准",
        "principle": "不以事后标准要求技术上不可能之事，也不允许以技术中立逃避基本注意义务。",
        "items": [
            {
                "id": "retrieval_augmented",
                "code": "措施 01",
                "title": "检索增强生成（RAG）",
                "nature": "technical",
                "nature_label": "事实性场景核心措施",
                "convertibility": 0.80,
                "summary": "在生成前检索权威知识库，以受控资料约束输出，降低事实性幻觉概率。",
                "note": "对高校报考信息、医疗指引等事实性场景，属于成本可控且效果明确的技术措施。",
                "citation_id": "tech-rag",
            },
            {
                "id": "source_citation",
                "code": "措施 02",
                "title": "来源标注与可追溯",
                "nature": "technical",
                "nature_label": "透明度措施",
                "convertibility": 0.76,
                "summary": "为事实性结论提供来源链接或文号，便于用户核验。",
                "note": "来源标注同时服务于透明度义务与用户核实能力，是判断信赖合理性的重要因素。",
                "citation_id": "tech-rag",
            },
            {
                "id": "confidence_signal",
                "code": "措施 03",
                "title": "置信度提示",
                "nature": "technical",
                "nature_label": "不确定性披露",
                "convertibility": 0.64,
                "summary": "对低置信度输出作显式提示，引导用户审慎使用。",
                "note": "单独使用效果有限，须与来源标注、人工复核组合。",
                "citation_id": "tech-rag",
            },
            {
                "id": "human_review",
                "code": "措施 04",
                "title": "高风险场景人工复核",
                "nature": "technical",
                "nature_label": "控制能力匹配措施",
                "convertibility": 0.78,
                "summary": "对报考、医疗、金融等高风险事实性问答设置人工抽检或强制复核。",
                "note": "是否设置复核取决于场景风险与平台控制力，不要求对所有输出逐一人工审核。",
                "citation_id": "tech-rag",
            },
            {
                "id": "fact_check",
                "code": "措施 05",
                "title": "事实核查与纠错机制",
                "nature": "technical",
                "nature_label": "持续治理措施",
                "convertibility": 0.72,
                "summary": "建立事实性内容核查规则、错误反馈与快速更正通道。",
                "note": "与投诉举报机制衔接，可证明平台已建立合理的风险控制流程。",
                "citation_id": "tech-rag",
            },
            {
                "id": "prominent_disclaimer",
                "code": "措施 06",
                "title": "显著提示说明",
                "nature": "technical",
                "nature_label": "首案确立的核心义务",
                "convertibility": 0.84,
                "summary": "在交互界面以显著方式提示幻觉风险与核实建议，而非仅置于用户协议。",
                "note": "杭州首案将「显著提示说明义务」与「可靠性基本保障义务」并列为判断重点。",
                "citation_id": "case-hangzhou",
            },
            {
                "id": "content_label",
                "code": "措施 07",
                "title": "生成内容标识",
                "nature": "technical",
                "nature_label": "合规基础措施",
                "convertibility": 0.50,
                "summary": "对生成内容添加显式或隐式标识。",
                "note": "属于合规底线，但不能替代针对具体场景的准确性保障措施。",
                "citation_id": "genai-12",
            },
            {
                "id": "red_team",
                "code": "措施 08",
                "title": "上线前测试与红队评估",
                "nature": "technical",
                "nature_label": "事前预防措施",
                "convertibility": 0.62,
                "summary": "针对高风险问答开展幻觉测试、红队评估并留存记录。",
                "note": "可用于证明平台已尽事前合理注意，但不免除上线后的持续监测义务。",
                "citation_id": "tech-rag",
            },
        ],
    },
]

# 义务条款 → 应配套的技术 / 管理措施
DUTY_MEASURE_MAP: dict[str, list[str]] = {
    "art4_5": ["retrieval_augmented", "source_citation", "fact_check"],
    "art9": ["content_label", "fact_check"],
    "art10": ["prominent_disclaimer"],
    "art12": ["content_label"],
    "civil1165": [],
    "accuracy_notice": ["prominent_disclaimer"],
    "risk_warning": ["prominent_disclaimer"],
    "liability_limit": [],
    "service_commitment": ["retrieval_augmented", "source_citation", "human_review"],
}

TECH_MEASURES: list[dict[str, Any]] = [
    {
        "id": "retrieval_augmented",
        "name": "检索增强生成（RAG）",
        "short": "RAG",
        "description": "生成前检索权威知识库，以受控语料约束输出。",
        "weight": 0.16,
    },
    {
        "id": "source_citation",
        "name": "来源标注",
        "short": "来源",
        "description": "事实性结论附来源链接、文号或出处。",
        "weight": 0.12,
    },
    {
        "id": "confidence_signal",
        "name": "置信度提示",
        "short": "置信度",
        "description": "对低置信度内容作显式不确定性提示。",
        "weight": 0.10,
    },
    {
        "id": "human_review",
        "name": "人工复核",
        "short": "复核",
        "description": "高风险场景设置人工抽检或强制复核。",
        "weight": 0.14,
    },
    {
        "id": "fact_check",
        "name": "事实核查机制",
        "short": "核查",
        "description": "建立事实核查规则与错误反馈更正通道。",
        "weight": 0.12,
    },
    {
        "id": "prominent_disclaimer",
        "name": "显著提示说明",
        "short": "提示",
        "description": "交互界面显著提示幻觉风险与核实建议。",
        "weight": 0.18,
    },
    {
        "id": "content_label",
        "name": "生成内容标识",
        "short": "标识",
        "description": "对生成内容添加显式或隐式标识。",
        "weight": 0.08,
    },
    {
        "id": "red_team",
        "name": "上线前红队测试",
        "short": "红队",
        "description": "上线前开展幻觉测试与风险评估并留痕。",
        "weight": 0.10,
    },
]

# 不同场景下各技术措施的权重（合计为 1.0）
SCENARIO_WEIGHTS: dict[str, dict[str, float]] = {
    "education": {
        "retrieval_augmented": 0.20,
        "source_citation": 0.14,
        "confidence_signal": 0.10,
        "human_review": 0.14,
        "fact_check": 0.14,
        "prominent_disclaimer": 0.12,
        "content_label": 0.06,
        "red_team": 0.10,
    },
    "medical": {
        "retrieval_augmented": 0.20,
        "source_citation": 0.14,
        "confidence_signal": 0.10,
        "human_review": 0.18,
        "fact_check": 0.14,
        "prominent_disclaimer": 0.12,
        "content_label": 0.04,
        "red_team": 0.08,
    },
    "finance": {
        "retrieval_augmented": 0.20,
        "source_citation": 0.14,
        "confidence_signal": 0.10,
        "human_review": 0.16,
        "fact_check": 0.14,
        "prominent_disclaimer": 0.14,
        "content_label": 0.04,
        "red_team": 0.08,
    },
    "legal": {
        "retrieval_augmented": 0.18,
        "source_citation": 0.16,
        "confidence_signal": 0.10,
        "human_review": 0.14,
        "fact_check": 0.14,
        "prominent_disclaimer": 0.14,
        "content_label": 0.04,
        "red_team": 0.10,
    },
    "general": {
        "retrieval_augmented": 0.16,
        "source_citation": 0.12,
        "confidence_signal": 0.10,
        "human_review": 0.14,
        "fact_check": 0.12,
        "prominent_disclaimer": 0.18,
        "content_label": 0.08,
        "red_team": 0.10,
    },
}

SCENARIOS: list[dict[str, str]] = [
    {
        "id": "education",
        "name": "高校报考信息查询",
        "description": "招生政策、分数线、专业目录等事实性问答，属于首案典型场景。",
        "risk": "high",
        "risk_label": "高风险 · 事实性",
    },
    {
        "id": "medical",
        "name": "医疗健康信息",
        "description": "用药、诊疗建议等高风险内容，涉及人身权益邻近领域。",
        "risk": "high",
        "risk_label": "高风险 · 人身邻近",
    },
    {
        "id": "finance",
        "name": "金融投资信息",
        "description": "理财、证券信息等财产性决策场景，损失易扩散。",
        "risk": "high",
        "risk_label": "高风险 · 财产决策",
    },
    {
        "id": "legal",
        "name": "法律咨询服务",
        "description": "法条解读、程序指引等专业信息，准确性要求较高。",
        "risk": "medium",
        "risk_label": "中风险 · 专业信息",
    },
    {
        "id": "general",
        "name": "一般信息问答",
        "description": "日常生活、知识科普等低风险场景。",
        "risk": "low",
        "risk_label": "低风险 · 一般信息",
    },
]

# 场景对应的最低技术保障阈值
SCENARIO_THRESHOLDS: dict[str, float] = {
    "education": 0.62,
    "medical": 0.66,
    "finance": 0.64,
    "legal": 0.60,
    "general": 0.50,
}

# 四步审查框架
REVIEW_STEPS: list[dict[str, Any]] = [
    {
        "id": "loss",
        "index": "01",
        "name": "损失类型甄别",
        "en": "LOSS SCREENING",
        "question": "本案损失属于哪一类型？",
        "description": "区分纯粹经济损失与绝对权、人身权益侵害，决定后续证明重心。",
        "output": "证明重心：独立证成注意义务违反",
        "detail": "纯粹经济损失受「弱保护」，可赔性受严格限制，不能由权益受损直接推定过错。",
    },
    {
        "id": "duty",
        "index": "02",
        "name": "义务来源识别",
        "en": "DUTY IDENTIFICATION",
        "question": "可援引的义务来自哪一层、哪几条？",
        "description": "逐条对照法定作为义务、合同义务转介与技术可行性边界，筛除不具侵权法效力的规范。",
        "output": "义务清单：规范性质 + 可转化强度",
        "detail": "法定规范须区分保护性规范与管理性规范；合同条款须经格式条款效力审查。",
    },
    {
        "id": "breach",
        "index": "03",
        "name": "违反判断",
        "en": "BREACH ASSESSMENT",
        "question": "平台是否采取了与自身控制能力相匹配的措施？",
        "description": "以技术可行性清单为参照，判断平台是否达到合理注意标准。",
        "output": "违反程度：措施覆盖度 × 场景阈值",
        "detail": "不以事后标准要求技术上不可能之事，也不允许以技术中立架空基本注意义务。",
    },
    {
        "id": "causation",
        "index": "04",
        "name": "因果与可预见性过滤",
        "en": "CAUSATION FILTER",
        "question": "义务违反与损失之间是否具有规范关联？",
        "description": "审视用户信赖合理性、可预见性与介入因素，防止「有义务违反即赔偿」。",
        "output": "责任范围：可预见性 × 信赖合理性",
        "detail": "用户自身核实能力、平台提示显著性以及第三人介入均会影响因果链条。",
    },
]

LOSS_TYPES: list[dict[str, str]] = [
    {
        "id": "pure_economic",
        "name": "纯粹经济损失",
        "description": "因信赖错误信息遭受的经济损失，不含人身损害或绝对权侵害。",
        "tag": "弱保护 · 须独立证成义务",
    },
    {
        "id": "rights_infringement",
        "name": "绝对权 / 人身权益侵害",
        "description": "名誉、隐私、个人信息、人身权益等受到现实侵害。",
        "tag": "可初步推定过错",
    },
    {
        "id": "mixed",
        "name": "混合型损害",
        "description": "同时存在权益侵害与后续经济波动，需分层处理。",
        "tag": "分层评价",
    },
]

FORESEEABILITY_OPTIONS: list[dict[str, str]] = [
    {"id": "high", "name": "高度可预见", "description": "同类风险已被监管文件、行业报告或既往事件反复提示。"},
    {"id": "medium", "name": "一般可预见", "description": "依平台规模与控制能力，应当预见但未充分重视。"},
    {"id": "low", "name": "难以预见", "description": "输出内容异常、个案化程度高，超出合理预见范围。"},
]
