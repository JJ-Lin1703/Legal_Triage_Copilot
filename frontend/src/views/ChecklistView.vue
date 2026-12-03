<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import ScoreRing from '@/components/ScoreRing.vue'
import { useTriageStore } from '@/stores/triage'

const store = useTriageStore()

interface TemplateItem {
  id: string
  step: 'loss' | 'duty' | 'breach' | 'causation'
  title: string
  note: string
  basis: string
}

const stepMeta = [
  { id: 'loss', index: '01', name: '损失类型甄别', en: 'LOSS SCREENING' },
  { id: 'duty', index: '02', name: '义务来源识别', en: 'DUTY IDENTIFICATION' },
  { id: 'breach', index: '03', name: '违反判断', en: 'BREACH ASSESSMENT' },
  { id: 'causation', index: '04', name: '因果与可预见性过滤', en: 'CAUSATION FILTER' },
] as const

const items: TemplateItem[] = [
  { id: 'L-01', step: 'loss', title: '损失类型是否被准确识别', note: '区分纯粹经济损失、绝对权侵害与混合型损害，决定证明重心。', basis: '《民法典》第 1165 条第 1 款' },
  { id: 'L-02', step: 'loss', title: '损失范围与数额是否可确定', note: '记录直接损失、间接支出及其与错误输出之间的关联。', basis: '纯粹经济损失的可赔性限制' },
  { id: 'L-03', step: 'loss', title: '场景风险等级是否校准', note: '结合服务类型、受众与用途，确定技术保障的场景阈值。', basis: '场景化过错认定标准' },
  { id: 'D-01', step: 'duty', title: '是否完成保护性规范与管理性规范的甄别', note: '确认援引条款是否以保护特定主体权益为目的。', basis: '《暂行办法》第 4 条第（五）项、第 10 条' },
  { id: 'D-02', step: 'duty', title: '是否剥离不能转化的管理性规范', note: '避免将行政合规瑕疵直接等同于民事侵权过错。', basis: '规范性质甄别理论' },
  { id: 'D-03', step: 'duty', title: '合同条款是否经效力审查并可转介', note: '审查提示是否显著、内容是否具体，责任限制条款是否有效。', basis: '《民法典》第 496—497 条、第 506 条' },
  { id: 'D-04', step: 'duty', title: '技术可行性边界是否校准', note: '以损害发生时的技术水平和防范成本确定义务上限。', basis: '合理控制能力边界' },
  { id: 'D-05', step: 'duty', title: '是否存在加重义务的特别承诺', note: '可靠性承诺会抬高相对人信赖的合理性与义务标准。', basis: '合同义务转介理论' },
  { id: 'B-01', step: 'breach', title: '是否履行显著提示说明义务', note: '提示应置于交互界面，而非仅存在于用户协议。', basis: '杭州首案 · 显著提示说明义务' },
  { id: 'B-02', step: 'breach', title: '准确性保障措施是否达到场景阈值', note: '按场景权重核算 RAG、来源标注、置信度提示等措施的覆盖度。', basis: '《暂行办法》第 4 条第（五）项' },
  { id: 'B-03', step: 'breach', title: '事实性内容是否设置核查或人工复核', note: '高风险事实性问答应设置抽检或强制复核机制。', basis: '技术可行性清单 · 措施 04、05' },
  { id: 'B-04', step: 'breach', title: '生成内容标识义务是否履行', note: '标识缺失不单独成立过错，但可作平台控制能力的辅助证据。', basis: '《暂行办法》第 12 条' },
  { id: 'B-05', step: 'breach', title: '技术措施是否与场景风险相匹配', note: '审查措施成本与场景风险是否成比例。', basis: '合理控制能力边界' },
  { id: 'C-01', step: 'causation', title: '用户信赖是否具有合理性', note: '结合提示显著性、来源标注与用户核实条件判断。', basis: '因果关系的信赖基础' },
  { id: 'C-02', step: 'causation', title: '损害是否处于可预见范围', note: '同类风险是否已被监管文件、行业报告或既往事件提示。', basis: '可预见性规则' },
  { id: 'C-03', step: 'causation', title: '是否存在中断因果的介入因素', note: '第三人行为、用户自身重大过失等均可能削弱因果链条。', basis: '因果关系中断理论' },
  { id: 'C-04', step: 'causation', title: '是否完成因果强度过滤', note: '防止「有义务违反即赔偿」的简单化，限定责任范围。', basis: '四步审查框架 · 第四步' },
]

const STORAGE_KEY = 'ltc.checklist.v1'
const checked = ref<Record<string, boolean>>({})
const filter = ref<string>('all')
const loadedReport = ref(false)

const filteredSteps = computed(() =>
  filter.value === 'all' ? stepMeta : stepMeta.filter((step) => step.id === filter.value),
)

const doneCount = computed(() => items.filter((item) => checked.value[item.id]).length)
const progress = computed(() => Math.round((doneCount.value / items.length) * 100))

function stepItems(stepId: string) {
  return items.filter((item) => item.step === stepId)
}

function stepDone(stepId: string) {
  return stepItems(stepId).filter((item) => checked.value[item.id]).length
}

function toggle(id: string) {
  checked.value[id] = !checked.value[id]
  loadedReport.value = false
}

function resetAll() {
  checked.value = {}
  loadedReport.value = false
}

function loadReportState() {
  if (!store.report) return
  for (const entry of store.report.checklist) {
    checked.value[entry.id] = entry.status === 'satisfied'
  }
  loadedReport.value = true
}

function printChecklist() {
  window.print()
}

onMounted(() => {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) checked.value = JSON.parse(raw)
  } catch {
    checked.value = {}
  }
  store.ensureOptions()
})

watch(
  checked,
  (value) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(value))
  },
  { deep: true },
)
</script>

<template>
  <div class="page checklist-page">
    <header class="page-head">
      <div>
        <span class="eyebrow">ELEMENT CHECKLIST / 实务工具</span>
        <h1>平台过错判断要素清单</h1>
        <p>
          《AI 幻觉场景下平台过错判断要素清单》——将抽象教义学转化为可逐项核验的判断作业，
          供裁判说理与平台合规自查使用。
        </p>
      </div>
      <div class="head-actions no-print">
        <button v-if="store.report" class="btn btn-secondary btn-sm" @click="loadReportState">
          <AppIcon name="download" :size="14" />
          载入最近报告
        </button>
        <button class="btn btn-secondary btn-sm" @click="printChecklist">
          <AppIcon name="print" :size="14" />
          打印清单
        </button>
      </div>
    </header>

    <div class="checklist-layout">
      <section class="checklist-main">
        <div class="filter-bar no-print">
          <button
            type="button"
            class="filter-tab"
            :class="{ 'is-active': filter === 'all' }"
            @click="filter = 'all'"
          >
            全部要素
            <span>{{ doneCount }}/{{ items.length }}</span>
          </button>
          <button
            v-for="step in stepMeta"
            :key="step.id"
            type="button"
            class="filter-tab"
            :class="{ 'is-active': filter === step.id }"
            @click="filter = step.id"
          >
            {{ step.name }}
            <span>{{ stepDone(step.id) }}/{{ stepItems(step.id).length }}</span>
          </button>
        </div>

        <div class="group-list">
          <section v-for="step in filteredSteps" :key="step.id" class="checklist-group">
            <header class="group-head">
              <div class="group-index">{{ step.index }}</div>
              <div>
                <span class="group-en">{{ step.en }}</span>
                <h2>{{ step.name }}</h2>
              </div>
              <span class="group-progress">{{ stepDone(step.id) }} / {{ stepItems(step.id).length }}</span>
            </header>

            <ul>
              <li
                v-for="item in stepItems(step.id)"
                :key="item.id"
                class="check-item"
                :class="{ 'is-done': checked[item.id] }"
                @click="toggle(item.id)"
              >
                <span class="check-box">
                  <AppIcon v-if="checked[item.id]" name="check" :size="12" />
                </span>
                <div class="check-copy">
                  <div class="check-heading">
                    <span class="check-code">{{ item.id }}</span>
                    <strong>{{ item.title }}</strong>
                  </div>
                  <p>{{ item.note }}</p>
                  <span class="check-basis">{{ item.basis }}</span>
                </div>
              </li>
            </ul>
          </section>
        </div>

        <p class="print-foot">
          Legal Triage Copilot · 平台过错判断要素清单 · 本清单为学术研究演示，不构成法律意见
        </p>
      </section>

      <aside class="checklist-aside no-print">
        <div class="progress-card">
          <ScoreRing :value="progress" :size="120" :stroke="6" tone="gold" suffix="%" label="完成度" />
          <div class="progress-copy">
            <span class="aside-kicker">CHECKLIST PROGRESS</span>
            <h3>{{ doneCount }} / {{ items.length }} 项已核验</h3>
            <p>
              {{
                progress === 100
                  ? '全部要素已核验，可结合审查报告形成完整判断。'
                  : progress >= 60
                    ? '主体要素已覆盖，建议补齐因果过滤与提示义务要点。'
                    : '建议按「损失—义务—违反—因果」顺序逐项推进。'
              }}
            </p>
          </div>
        </div>

        <div v-if="store.report" class="report-link">
          <span class="aside-kicker">LATEST REPORT</span>
          <strong>{{ store.report.case_name }}</strong>
          <div class="report-meta">
            <span>{{ store.report.verdict.label }}</span>
            <span>{{ store.report.report_id }}</span>
          </div>
          <button class="btn btn-secondary btn-sm" @click="loadReportState">
            同步报告状态
            <AppIcon name="arrow-right" :size="13" />
          </button>
        </div>

        <div class="usage-card">
          <span class="aside-kicker">HOW TO USE</span>
          <h3>使用说明</h3>
          <ol>
            <li><span>壹</span>先完成损失类型甄别，确定证明重心。</li>
            <li><span>贰</span>逐条核对义务来源，剥离管理性规范。</li>
            <li><span>叁</span>以技术可行性清单衡量违反程度。</li>
            <li><span>肆</span>最后进行因果与可预见性过滤。</li>
          </ol>
        </div>

        <div class="aside-quote">
          <AppIcon name="quote" :size="16" />
          <p>清单的意义，在于让「综合认定」变成可以逐项反驳的判断。</p>
          <span>项目研究 · 平台过错判断要素清单</span>
        </div>

        <button class="btn btn-ghost btn-sm reset-btn" type="button" @click="resetAll">
          <AppIcon name="close" :size="13" />
          重置全部勾选
        </button>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 24px;
}

.page-head h1 {
  margin: 9px 0 8px;
  font-size: 34px;
}

.page-head p {
  max-width: 720px;
  font-size: 13px;
  line-height: 1.8;
  color: var(--muted);
}

.head-actions {
  display: flex;
  gap: 8px;
  flex: none;
}

.checklist-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 310px;
  gap: 26px;
  align-items: start;
}

/* 过滤 */

.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--line);
}

.filter-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 31px;
  padding: 0 12px;
  border-radius: 4px;
  font-size: 10.5px;
  color: var(--ink-500);
  transition: all 0.18s var(--ease);
}

.filter-tab span {
  font-family: var(--font-mono);
  font-size: 8px;
  color: var(--ink-300);
}

.filter-tab:hover {
  color: var(--ink-900);
  background: rgba(255, 253, 248, 0.7);
}

.filter-tab.is-active {
  color: #f7f2e6;
  background: var(--ink-800);
}

.filter-tab.is-active span {
  color: rgba(247, 242, 230, 0.55);
}

/* 分组 */

.group-list {
  display: flex;
  flex-direction: column;
  gap: 22px;
  margin-top: 22px;
}

.checklist-group {
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
  overflow: hidden;
}

.group-head {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 20px;
  border-bottom: 1px solid var(--line);
  background: linear-gradient(180deg, rgba(239, 229, 209, 0.26), transparent);
}

.group-index {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--gold-deep);
}

.group-en {
  font-family: var(--font-mono);
  font-size: 7px;
  letter-spacing: 0.12em;
  color: var(--ink-300);
}

.group-head h2 {
  font-size: 17px;
}

.group-progress {
  margin-left: auto;
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--ink-400);
}

.check-item {
  display: flex;
  gap: 13px;
  padding: 15px 20px;
  cursor: pointer;
  transition: background 0.18s var(--ease);
}

.check-item + .check-item {
  border-top: 1px dashed var(--line);
}

.check-item:hover {
  background: rgba(239, 229, 209, 0.18);
}

.check-item.is-done {
  background: rgba(228, 236, 231, 0.26);
}

.check-box {
  display: grid;
  place-items: center;
  flex: none;
  width: 19px;
  height: 19px;
  margin-top: 2px;
  border: 1px solid var(--line-strong);
  border-radius: 3px;
  color: #fff;
  background: #fff;
  transition: all 0.18s var(--ease);
}

.check-item.is-done .check-box {
  border-color: var(--jade);
  background: var(--jade);
}

.check-copy {
  flex: 1;
}

.check-heading {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.check-code {
  font-family: var(--font-mono);
  font-size: 8px;
  color: var(--ink-300);
}

.check-heading strong {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ink-800);
}

.check-item.is-done .check-heading strong {
  color: var(--ink-500);
}

.check-copy p {
  margin-top: 3px;
  font-size: 10.5px;
  line-height: 1.7;
  color: var(--muted);
}

.check-basis {
  display: inline-block;
  margin-top: 4px;
  font-size: 8.5px;
  color: var(--ink-300);
}

.print-foot {
  display: none;
  margin-top: 20px;
  font-size: 8.5px;
  color: var(--ink-400);
  text-align: center;
}

/* 侧栏 */

.checklist-aside {
  position: sticky;
  top: calc(var(--topbar-h) + 20px);
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.progress-card {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 20px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
}

.progress-copy {
  flex: 1;
}

.aside-kicker {
  font-family: var(--font-mono);
  font-size: 7.5px;
  letter-spacing: 0.13em;
  color: var(--gold-deep);
}

.progress-copy h3 {
  margin: 5px 0 5px;
  font-family: var(--font-serif);
  font-size: 14px;
  line-height: 1.4;
}

.progress-copy p {
  font-size: 9.5px;
  line-height: 1.65;
  color: var(--muted);
}

.report-link,
.usage-card {
  padding: 18px 20px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
}

.report-link strong {
  display: block;
  margin: 5px 0 6px;
  font-family: var(--font-serif);
  font-size: 12.5px;
  color: var(--ink-900);
}

.report-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 11px;
  font-size: 8.5px;
  color: var(--ink-400);
}

.usage-card h3 {
  margin: 5px 0 12px;
  font-size: 15px;
}

.usage-card ol {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.usage-card li {
  display: flex;
  gap: 8px;
  font-size: 9.5px;
  line-height: 1.6;
  color: var(--text-soft);
}

.usage-card li span {
  flex: none;
  font-family: var(--font-serif);
  font-size: 9px;
  color: var(--gold-deep);
}

.aside-quote {
  padding: 18px 20px;
  border: 1px solid rgba(207, 174, 116, 0.24);
  border-radius: var(--radius);
  color: var(--gold-deep);
  background: linear-gradient(160deg, rgba(239, 229, 209, 0.42), rgba(250, 247, 239, 0.7));
}

.aside-quote p {
  margin-top: 7px;
  font-family: var(--font-serif);
  font-size: 11px;
  line-height: 1.8;
  color: var(--ink-800);
}

.aside-quote span {
  display: block;
  margin-top: 7px;
  font-size: 8px;
  color: var(--ink-400);
}

.reset-btn {
  align-self: flex-start;
}

/* 响应式 */

@media (max-width: 1080px) {
  .checklist-layout {
    grid-template-columns: 1fr;
  }

  .checklist-aside {
    position: static;
    display: grid;
    grid-template-columns: 1fr 1fr;
  }

  .aside-quote,
  .reset-btn {
    grid-column: span 2;
  }
}

@media (max-width: 760px) {
  .page-head {
    flex-direction: column;
    align-items: flex-start;
  }

  .checklist-aside {
    grid-template-columns: 1fr;
  }

  .aside-quote,
  .reset-btn {
    grid-column: auto;
  }

  .filter-bar {
    gap: 3px;
  }
}

@media print {
  .print-foot {
    display: block;
  }

  .check-item {
    break-inside: avoid;
  }
}
</style>
