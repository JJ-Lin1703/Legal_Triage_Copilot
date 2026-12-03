<script setup lang="ts">
import { computed } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import ScoreRing from '@/components/ScoreRing.vue'
import type { ChecklistItem, ChecklistStatus, TriageReport } from '@/types'

const props = defineProps<{ report: TriageReport }>()
const emit = defineEmits<{ (event: 'back'): void; (event: 'restart'): void }>()

const ringTone = computed(() => {
  if (props.report.verdict.tone === 'fault') return 'red'
  if (props.report.verdict.tone === 'clear') return 'jade'
  return 'gold'
})

const generatedAt = computed(() =>
  new Date(props.report.generated_at).toLocaleString('zh-CN', { hour12: false }),
)

const checklistGroups = computed(() => {
  const groups: { step: string; label: string; items: ChecklistItem[] }[] = []
  for (const item of props.report.checklist) {
    let group = groups.find((entry) => entry.step === item.step)
    if (!group) {
      group = { step: item.step, label: item.step_label, items: [] }
      groups.push(group)
    }
    group.items.push(item)
  }
  return groups
})

const statusMeta: Record<ChecklistStatus, { label: string; icon: string; className: string }> = {
  satisfied: { label: '已满足', icon: 'check', className: 'is-satisfied' },
  partial: { label: '部分满足', icon: 'minus', className: 'is-partial' },
  missing: { label: '未满足', icon: 'close', className: 'is-missing' },
}

function printReport() {
  window.print()
}

function exportJson() {
  const blob = new Blob([JSON.stringify(props.report, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${props.report.report_id}-审查报告.json`
  link.click()
  URL.revokeObjectURL(url)
}
</script>

<template>
  <article class="report fade-up">
    <!-- 结论 -->
    <header class="verdict" :class="`tone-${report.verdict.tone}`">
      <div class="verdict-watermark" aria-hidden="true">{{ report.verdict.label.slice(0, 2) }}</div>
      <div class="verdict-seal">
        <span>{{ report.verdict.label.slice(0, 2) }}</span>
        <small>LTC</small>
      </div>
      <div class="verdict-copy">
        <span class="verdict-eyebrow">ASSESSMENT RESULT · {{ report.report_id }}</span>
        <h1>{{ report.verdict.label }}</h1>
        <p>{{ report.verdict.summary }}</p>
        <div class="verdict-meta">
          <span>{{ report.case_name }}</span>
          <i></i>
          <span>{{ generatedAt }}</span>
          <i></i>
          <span>{{ report.framework_version }}</span>
        </div>
      </div>
      <div class="verdict-score">
        <ScoreRing :value="report.verdict.confidence" :size="112" :stroke="5" :tone="ringTone" suffix="%" label="结论置信度" />
      </div>
    </header>

    <div class="report-toolbar no-print">
      <button class="btn btn-ghost btn-sm" @click="emit('back')">
        <AppIcon name="arrow-left" :size="14" />
        返回修改要素
      </button>
      <div class="toolbar-right">
        <button class="btn btn-secondary btn-sm" @click="exportJson">
          <AppIcon name="download" :size="14" />
          导出 JSON
        </button>
        <button class="btn btn-secondary btn-sm" @click="printReport">
          <AppIcon name="print" :size="14" />
          打印报告
        </button>
        <button class="btn btn-primary btn-sm" @click="emit('restart')">
          <AppIcon name="spark" :size="14" />
          新建审查
        </button>
      </div>
    </div>

    <!-- 维度 -->
    <section class="dimension-grid">
      <article v-for="dimension in report.dimensions" :key="dimension.key" class="dimension-card">
        <div class="dimension-head">
          <span>{{ dimension.label }}</span>
          <strong>{{ dimension.value }}</strong>
        </div>
        <div class="meter" :class="{ 'meter-red': dimension.key === 'breach', 'meter-jade': dimension.key === 'causation' }">
          <span :style="{ width: `${dimension.value}%` }"></span>
        </div>
        <em>{{ dimension.stance }}</em>
        <p>{{ dimension.note }}</p>
      </article>
    </section>

    <!-- 义务矩阵 + 技术覆盖 -->
    <div class="analysis-grid">
      <section class="panel block">
        <header class="block-head">
          <div>
            <span class="block-kicker">DUTY MATRIX / STEP 02</span>
            <h2>义务来源矩阵</h2>
          </div>
          <span class="chip">{{ report.duty_matrix.length }} 条规范</span>
        </header>
        <div class="table-wrap">
          <table class="duty-table">
            <thead>
              <tr>
                <th>层级</th>
                <th>规范 / 条款</th>
                <th>规范性质</th>
                <th>转化</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="row in report.duty_matrix"
                :key="row.id"
                :class="{ 'is-muted': !row.invoked }"
              >
                <td><span class="layer-badge" :class="row.layer">{{ row.layer_name }}</span></td>
                <td>
                  <strong>{{ row.code }}</strong>
                  <span>{{ row.title }}</span>
                  <small>{{ row.note }}</small>
                </td>
                <td><span class="nature-pill">{{ row.nature_label }}</span></td>
                <td>
                  <span class="convert-tag" :class="{ yes: row.converted }">
                    {{ row.converted ? '可转化' : row.invoked ? '受限' : '未援引' }}
                  </span>
                  <small class="conv-num">{{ Math.round(row.convertibility * 100) }}%</small>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="panel block tech-block">
        <header class="block-head">
          <div>
            <span class="block-kicker">TECH FEASIBILITY / STEP 03</span>
            <h2>技术措施覆盖</h2>
          </div>
        </header>
        <div class="tech-summary">
          <ScoreRing
            :value="report.tech_coverage.score"
            :size="104"
            :stroke="5"
            :tone="report.tech_coverage.score >= report.tech_coverage.threshold ? 'jade' : 'red'"
            suffix="%"
            label="加权覆盖"
          />
          <div class="tech-summary-copy">
            <div class="tech-threshold">
              <span>场景阈值</span>
              <strong>{{ report.tech_coverage.threshold }}%</strong>
            </div>
            <p>
              {{
                report.tech_coverage.score >= report.tech_coverage.threshold
                  ? '措施覆盖达到场景技术基准，违反判断以提示显著性等因素补强。'
                  : '措施覆盖低于场景技术基准，存在可归责于平台的技术缺口。'
              }}
            </p>
          </div>
        </div>
        <ul class="tech-list">
          <li v-for="measure in report.tech_coverage.gaps" :key="measure.id" :class="{ adopted: measure.adopted }">
            <span class="tech-status">
              <AppIcon :name="measure.adopted ? 'check' : 'close'" :size="12" />
            </span>
            <span class="tech-name">{{ measure.name }}</span>
            <span class="tech-weight">{{ measure.weight }}%</span>
          </li>
        </ul>
      </section>
    </div>

    <!-- 要素清单 -->
    <section class="panel block checklist-block">
      <header class="block-head">
        <div>
          <span class="block-kicker">ELEMENT CHECKLIST / 17 ITEMS</span>
          <h2>平台过错判断要素清单</h2>
        </div>
        <div class="checklist-summary">
          <span class="summary-pill is-satisfied">已满足 {{ report.checklist_summary.satisfied }}</span>
          <span class="summary-pill is-partial">部分 {{ report.checklist_summary.partial }}</span>
          <span class="summary-pill is-missing">未满足 {{ report.checklist_summary.missing }}</span>
        </div>
      </header>

      <div class="checklist-groups">
        <div v-for="group in checklistGroups" :key="group.step" class="checklist-group">
          <h3>{{ group.label }}</h3>
          <ul>
            <li v-for="item in group.items" :key="item.id" class="check-row">
              <span class="check-icon" :class="statusMeta[item.status].className">
                <AppIcon :name="statusMeta[item.status].icon" :size="12" />
              </span>
              <div class="check-body">
                <div class="check-title">
                  <span class="check-id">{{ item.id }}</span>
                  <strong>{{ item.item }}</strong>
                  <span class="status-tag" :class="statusMeta[item.status].className">
                    {{ statusMeta[item.status].label }}
                  </span>
                </div>
                <p>{{ item.note }}</p>
                <span class="check-basis">{{ item.basis }}</span>
              </div>
            </li>
          </ul>
        </div>
      </div>
    </section>

    <!-- 推理轨迹 -->
    <section class="panel block reasoning-block">
      <header class="block-head">
        <div>
          <span class="block-kicker">REASONING TRACE</span>
          <h2>审查推理轨迹</h2>
        </div>
        <span class="chip chip-gold">可回溯 · 可核验</span>
      </header>
      <ol class="reasoning-list">
        <li v-for="step in report.reasoning" :key="step.step">
          <span class="reason-index">{{ step.index }}</span>
          <div class="reason-body">
            <h3>{{ step.title }}</h3>
            <p>{{ step.text }}</p>
            <span class="reason-conclusion">{{ step.conclusion }}</span>
          </div>
        </li>
      </ol>
    </section>

    <!-- 规范引用 + 风险提示 -->
    <div class="bottom-grid">
      <section class="panel block">
        <header class="block-head">
          <div>
            <span class="block-kicker">CITATIONS</span>
            <h2>规范与文献引用</h2>
          </div>
          <span class="chip">{{ report.citations.length }} 项</span>
        </header>
        <ul class="citation-list">
          <li v-for="citation in report.citations" :key="citation.id">
            <span class="citation-cat">{{ citation.category }}</span>
            <div>
              <strong>{{ citation.title }}</strong>
              <span class="citation-source">{{ citation.source }}</span>
              <p>{{ citation.snippet }}</p>
            </div>
          </li>
        </ul>
      </section>

      <section class="risk-card">
        <header>
          <AppIcon name="alert" :size="17" />
          <h2>风险与补强提示</h2>
        </header>
        <ul>
          <li v-for="note in report.risk_notes" :key="note">{{ note }}</li>
        </ul>
        <footer>
          <span>本报告由规则引擎依据项目教义学框架生成</span>
          <strong>{{ report.report_id }}</strong>
        </footer>
      </section>
    </div>

    <p class="report-disclaimer">{{ report.disclaimer }}</p>
  </article>
</template>

<style scoped>
.report {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* ---------------- 结论 ---------------- */

.verdict {
  position: relative;
  display: grid;
  grid-template-columns: 84px minmax(0, 1fr) 150px;
  gap: 26px;
  align-items: center;
  padding: 32px 36px;
  border: 1px solid var(--line-strong);
  border-radius: var(--radius-lg);
  background:
    radial-gradient(700px 300px at 90% 0%, rgba(176, 141, 87, 0.14), transparent 65%),
    linear-gradient(150deg, #fffdf8, #f7f1e5);
  box-shadow: var(--shadow-md);
  overflow: hidden;
}

.verdict.tone-fault {
  border-color: rgba(166, 59, 42, 0.32);
  background:
    radial-gradient(700px 300px at 90% 0%, rgba(166, 59, 42, 0.12), transparent 65%),
    linear-gradient(150deg, #fffdf8, #f8efe8);
}

.verdict.tone-clear {
  border-color: rgba(62, 107, 89, 0.3);
  background:
    radial-gradient(700px 300px at 90% 0%, rgba(62, 107, 89, 0.12), transparent 65%),
    linear-gradient(150deg, #fffdf8, #f1f6f1);
}

.verdict-watermark {
  position: absolute;
  right: 190px;
  bottom: -36px;
  font-family: var(--font-serif);
  font-size: 160px;
  line-height: 1;
  color: rgba(23, 41, 58, 0.035);
  pointer-events: none;
}

.verdict-seal {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 3px;
  width: 84px;
  height: 84px;
  border: 2px solid var(--red);
  border-radius: 4px;
  color: var(--red);
  transform: rotate(-3deg);
  box-shadow: inset 0 0 0 3px rgba(166, 59, 42, 0.08);
}

.tone-clear .verdict-seal {
  border-color: var(--jade);
  color: var(--jade);
  box-shadow: inset 0 0 0 3px rgba(62, 107, 89, 0.08);
}

.tone-doubt .verdict-seal {
  border-color: var(--amber);
  color: var(--amber);
  box-shadow: inset 0 0 0 3px rgba(178, 122, 43, 0.08);
}

.verdict-seal span {
  font-family: var(--font-serif);
  font-size: 26px;
  font-weight: 600;
  line-height: 1;
  letter-spacing: 0.06em;
}

.verdict-seal small {
  font-family: var(--font-mono);
  font-size: 7px;
  letter-spacing: 0.2em;
}

.verdict-eyebrow {
  font-family: var(--font-mono);
  font-size: 9px;
  letter-spacing: 0.16em;
  color: var(--gold-deep);
}

.verdict-copy h1 {
  margin: 8px 0 8px;
  font-size: clamp(30px, 3vw, 42px);
  letter-spacing: 0.04em;
}

.verdict-copy > p {
  max-width: 760px;
  font-size: 13px;
  line-height: 1.85;
  color: var(--text-soft);
}

.verdict-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-top: 14px;
  font-size: 10px;
  color: var(--muted);
}

.verdict-meta i {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: var(--line-strong);
}

.verdict-score {
  display: flex;
  justify-content: flex-end;
}

/* ---------------- 工具条 ---------------- */

.report-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.toolbar-right {
  display: flex;
  gap: 8px;
}

/* ---------------- 维度 ---------------- */

.dimension-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.dimension-card {
  padding: 17px 18px 15px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
}

.dimension-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
}

.dimension-head span {
  font-size: 10.5px;
  letter-spacing: 0.06em;
  color: var(--muted);
}

.dimension-head strong {
  font-family: var(--font-serif);
  font-size: 27px;
  font-weight: 600;
  color: var(--ink-900);
}

.dimension-card .meter {
  margin: 9px 0 8px;
}

.dimension-card em {
  font-style: normal;
  font-size: 10px;
  letter-spacing: 0.04em;
  color: var(--gold-deep);
}

.dimension-card p {
  margin-top: 5px;
  font-size: 10px;
  line-height: 1.6;
  color: var(--muted);
}

/* ---------------- 通用块 ---------------- */

.block {
  padding: 24px 26px;
}

.block-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.block-kicker {
  font-family: var(--font-mono);
  font-size: 8px;
  letter-spacing: 0.14em;
  color: var(--gold-deep);
}

.block-head h2 {
  margin-top: 5px;
  font-size: 20px;
}

.analysis-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(300px, 0.75fr);
  gap: 16px;
}

/* 义务表 */

.table-wrap {
  overflow-x: auto;
}

.duty-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
}

.duty-table thead th {
  padding: 0 10px 9px;
  border-bottom: 1px solid var(--line);
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.08em;
  text-align: left;
  color: var(--muted);
}

.duty-table td {
  padding: 12px 10px;
  border-bottom: 1px dashed var(--line);
  vertical-align: top;
}

.duty-table tr:last-child td {
  border-bottom: none;
}

.duty-table tr.is-muted {
  opacity: 0.55;
}

.layer-badge {
  display: inline-block;
  padding: 3px 8px;
  border-radius: 3px;
  font-size: 9px;
  white-space: nowrap;
  color: var(--ink-600);
  background: var(--paper-deep);
}

.layer-badge.statutory {
  color: var(--gold-deep);
  background: var(--gold-soft);
}

.layer-badge.contract {
  color: var(--jade);
  background: var(--jade-soft);
}

.duty-table td:nth-child(2) strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-900);
}

.duty-table td:nth-child(2) > span {
  display: block;
  margin-top: 2px;
  font-size: 10px;
  color: var(--text-soft);
}

.duty-table td:nth-child(2) small {
  display: block;
  max-width: 310px;
  margin-top: 5px;
  font-size: 9px;
  line-height: 1.6;
  color: var(--ink-400);
}

.nature-pill {
  display: inline-block;
  padding: 2px 7px;
  border: 1px solid var(--line);
  border-radius: 3px;
  font-size: 8.5px;
  white-space: nowrap;
  color: var(--ink-500);
}

.convert-tag {
  display: inline-block;
  padding: 2px 7px;
  border-radius: 3px;
  font-size: 8.5px;
  white-space: nowrap;
  color: var(--amber);
  background: var(--amber-soft);
}

.convert-tag.yes {
  color: var(--jade);
  background: var(--jade-soft);
}

.conv-num {
  display: block;
  margin-top: 4px;
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--ink-400);
}

/* 技术覆盖 */

.tech-summary {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 4px 0 16px;
  border-bottom: 1px dashed var(--line);
}

.tech-summary-copy {
  flex: 1;
}

.tech-threshold {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  font-size: 10px;
  color: var(--muted);
}

.tech-threshold strong {
  font-family: var(--font-serif);
  font-size: 20px;
  color: var(--ink-900);
}

.tech-summary-copy p {
  margin-top: 7px;
  font-size: 10px;
  line-height: 1.65;
  color: var(--text-soft);
}

.tech-list {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px 12px;
  padding-top: 14px;
}

.tech-list li {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 5px 0;
  font-size: 9.5px;
  color: var(--ink-400);
}

.tech-list li.adopted {
  color: var(--ink-700);
}

.tech-status {
  display: grid;
  place-items: center;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  color: var(--red);
  background: var(--red-soft);
}

.tech-list li.adopted .tech-status {
  color: var(--jade);
  background: var(--jade-soft);
}

.tech-name {
  flex: 1;
}

.tech-weight {
  font-family: var(--font-mono);
  font-size: 8px;
  color: var(--ink-300);
}

/* ---------------- 清单 ---------------- */

.checklist-summary {
  display: flex;
  gap: 6px;
}

.summary-pill {
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 9px;
  white-space: nowrap;
}

.summary-pill.is-satisfied {
  color: var(--jade);
  background: var(--jade-soft);
}

.summary-pill.is-partial {
  color: var(--amber);
  background: var(--amber-soft);
}

.summary-pill.is-missing {
  color: var(--red);
  background: var(--red-soft);
}

.checklist-groups {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 22px 32px;
}

.checklist-group h3 {
  margin-bottom: 8px;
  padding-bottom: 7px;
  border-bottom: 1px solid var(--line);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.05em;
  color: var(--gold-deep);
}

.check-row {
  display: flex;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px dashed var(--line);
}

.check-row:last-child {
  border-bottom: none;
}

.check-icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 20px;
  height: 20px;
  margin-top: 2px;
  border-radius: 50%;
}

.is-satisfied .check-icon,
.check-icon.is-satisfied {
  color: var(--jade);
  background: var(--jade-soft);
}

.check-icon.is-partial {
  color: var(--amber);
  background: var(--amber-soft);
}

.check-icon.is-missing {
  color: var(--red);
  background: var(--red-soft);
}

.check-body {
  flex: 1;
  min-width: 0;
}

.check-title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}

.check-id {
  font-family: var(--font-mono);
  font-size: 8px;
  color: var(--ink-300);
}

.check-title strong {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink-800);
}

.status-tag {
  padding: 1px 6px;
  border-radius: 3px;
  font-size: 8px;
}

.status-tag.is-satisfied {
  color: var(--jade);
  background: var(--jade-soft);
}

.status-tag.is-partial {
  color: var(--amber);
  background: var(--amber-soft);
}

.status-tag.is-missing {
  color: var(--red);
  background: var(--red-soft);
}

.check-body p {
  margin-top: 3px;
  font-size: 10px;
  line-height: 1.65;
  color: var(--muted);
}

.check-basis {
  display: inline-block;
  margin-top: 3px;
  font-size: 8.5px;
  letter-spacing: 0.03em;
  color: var(--ink-300);
}

/* ---------------- 推理 ---------------- */

.reasoning-list {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px 34px;
}

.reasoning-list li {
  display: flex;
  gap: 14px;
}

.reason-index {
  display: grid;
  place-items: center;
  flex: none;
  width: 32px;
  height: 32px;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  font-family: var(--font-serif);
  font-size: 11px;
  color: var(--gold-deep);
}

.reason-body h3 {
  margin-bottom: 4px;
  font-size: 13px;
}

.reason-body p {
  font-size: 10px;
  line-height: 1.7;
  color: var(--muted);
}

.reason-conclusion {
  display: inline-block;
  margin-top: 7px;
  padding: 3px 8px;
  border-left: 2px solid var(--gold);
  font-size: 9px;
  color: var(--ink-600);
  background: rgba(239, 229, 209, 0.32);
}

/* ---------------- 引用 + 风险 ---------------- */

.bottom-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(300px, 0.8fr);
  gap: 16px;
}

.citation-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.citation-list li {
  display: flex;
  gap: 12px;
  padding-bottom: 12px;
  border-bottom: 1px dashed var(--line);
}

.citation-list li:last-child {
  padding-bottom: 0;
  border-bottom: none;
}

.citation-cat {
  flex: none;
  align-self: flex-start;
  padding: 1px 6px;
  border: 1px solid var(--line);
  border-radius: 3px;
  font-size: 8px;
  color: var(--gold-deep);
}

.citation-list strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: var(--ink-800);
}

.citation-source {
  display: block;
  margin: 1px 0 3px;
  font-size: 8.5px;
  color: var(--ink-300);
}

.citation-list p {
  font-size: 9.5px;
  line-height: 1.65;
  color: var(--muted);
}

.risk-card {
  display: flex;
  flex-direction: column;
  padding: 24px 26px;
  border: 1px solid rgba(166, 59, 42, 0.24);
  border-radius: var(--radius-lg);
  background:
    radial-gradient(400px 220px at 100% 0%, rgba(166, 59, 42, 0.08), transparent 70%),
    linear-gradient(160deg, #fffdf8, #faf0ea);
}

.risk-card header {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 12px;
  color: var(--red);
}

.risk-card h2 {
  font-size: 17px;
}

.risk-card ul {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.risk-card li {
  position: relative;
  padding-left: 15px;
  font-size: 10.5px;
  line-height: 1.7;
  color: var(--text-soft);
}

.risk-card li::before {
  content: '—';
  position: absolute;
  left: 0;
  color: rgba(166, 59, 42, 0.5);
}

.risk-card footer {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  margin-top: auto;
  padding-top: 16px;
  border-top: 1px solid rgba(166, 59, 42, 0.14);
  font-size: 8px;
  color: var(--ink-400);
}

.risk-card footer strong {
  font-family: var(--font-mono);
  font-weight: 500;
}

.report-disclaimer {
  font-size: 9px;
  line-height: 1.7;
  color: var(--ink-400);
  text-align: center;
}

/* ---------------- 响应式 ---------------- */

@media (max-width: 1180px) {
  .dimension-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .analysis-grid,
  .bottom-grid {
    grid-template-columns: 1fr;
  }

  .checklist-groups,
  .reasoning-list {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .verdict {
    grid-template-columns: 1fr;
    padding: 24px;
  }

  .verdict-seal {
    width: 64px;
    height: 64px;
  }

  .verdict-seal span {
    font-size: 20px;
  }

  .verdict-score {
    justify-content: flex-start;
  }

  .report-toolbar {
    flex-direction: column;
    align-items: flex-start;
  }

  .toolbar-right {
    flex-wrap: wrap;
  }

  .dimension-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media print {
  .report {
    gap: 12px;
  }

  .verdict {
    box-shadow: none;
  }

  .analysis-grid,
  .bottom-grid {
    grid-template-columns: 1fr;
  }

  .dimension-card,
  .block,
  .risk-card {
    break-inside: avoid;
  }
}
</style>
