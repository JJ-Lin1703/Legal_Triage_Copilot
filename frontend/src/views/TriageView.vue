<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import ResultReport from '@/components/ResultReport.vue'
import { useTriageStore } from '@/stores/triage'
import type {
  ContractSelection,
  ForeseeabilityLevel,
  LossTypeId,
  PromptLevel,
  ScenarioId,
  TechSelection,
} from '@/types'

const store = useTriageStore()
const step = ref(0)
const stepError = ref('')
const expandedLayer = ref('statutory')

const options = computed(() => store.options)
const draft = computed(() => store.draft)
const currentStep = computed(() => options.value?.review_steps[step.value])
const layers = computed(() => options.value?.duty_layers ?? [])
const techMeasures = computed(() => options.value?.tech_measures ?? [])

const promptOptions: { id: PromptLevel; name: string; desc: string }[] = [
  { id: 'none', name: '未作提示', desc: '交互界面未见风险提示' },
  { id: 'general', name: '一般提示', desc: '仅协议或二级页面提示' },
  { id: 'prominent', name: '显著提示', desc: '对话界面持续可见' },
]

const asideNotes: Record<string, { quote: string; source: string; points: string[] }> = {
  loss: {
    quote: '纯粹经济损失「须从被告是否违反注意义务进行判定」。',
    source: '杭州互联网法院 · 首例 AI 幻觉侵权案',
    points: ['损失类型决定证明重心', '弱保护不等于不予保护', '排除人身损害与绝对权侵害'],
  },
  duty: {
    quote: '《暂行办法》所设义务并非全部可用于过错认定，须经规范性质甄别。',
    source: '国内研究综述 · 义务分层',
    points: ['保护性规范方可转化', '管理性规范仅作间接证据', '合同条款须经效力审查'],
  },
  breach: {
    quote: '技术可行性是义务的边界，而非免责事由。',
    source: '项目技术观察 · 技术可行性边界',
    points: ['不以事后标准苛责平台', '不以技术中立逃避义务', '措施成本与场景风险成比例'],
  },
  causation: {
    quote: '因果链条因用户信赖及后续行为介入而延长，须区分情形判断。',
    source: '国内研究综述 · 因果关系',
    points: ['审查信赖合理性', '校准可预见性', '识别中断因果的介入因素'],
  },
}

const activeAside = computed(() => asideNotes[currentStep.value?.id ?? 'loss'])

const selectedStatutory = computed(() => draft.value.statutory_ids.length)
const selectedContract = computed(() => Object.values(draft.value.contract).filter(Boolean).length)
const selectedTech = computed(() => Object.values(draft.value.tech).filter(Boolean).length)

const coverage = computed(() => {
  if (!options.value) return { score: 0, threshold: 50, gapNames: [] as string[] }
  const weights = options.value.scenario_weights[draft.value.scenario] ?? {}
  const adopted = Object.entries(draft.value.tech)
    .filter(([, value]) => value)
    .map(([key]) => key)
  const score = adopted.reduce((total, key) => total + (weights[key] ?? 0), 0)
  const threshold =
    (options.value.scenario_thresholds[draft.value.scenario] ?? 0.5) +
    (draft.value.contract.service_commitment ? 0.08 : 0)
  const gapNames = techMeasures.value.filter((item) => !draft.value.tech[item.id as keyof TechSelection]).map((item) => item.name)
  return {
    score: Math.round(score * 100),
    threshold: Math.round(Math.min(threshold, 0.9) * 100),
    gapNames,
  }
})

const selectedScenario = computed(
  () => options.value?.scenarios.find((item) => item.id === draft.value.scenario),
)

function scrollTop() {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function goStep(index: number) {
  step.value = index
  stepError.value = ''
  scrollTop()
}

async function next() {
  stepError.value = ''
  if (step.value === 0 && !draft.value.case_name.trim()) {
    stepError.value = '请填写案件名称，便于生成可追溯的审查报告。'
    return
  }
  if (step.value === 1 && selectedStatutory.value === 0 && selectedContract.value === 0) {
    stepError.value = '请至少援引一条法定规范或一项合同条款，否则注意义务无从锚定。'
    return
  }
  if (step.value < 3) {
    goStep(step.value + 1)
    return
  }
  await store.analyze()
  if (store.report) scrollTop()
}

function previous() {
  stepError.value = ''
  if (step.value > 0) goStep(step.value - 1)
}

async function loadSample() {
  await store.loadSample()
  step.value = 0
  stepError.value = ''
  scrollTop()
}

function toggleStatutory(id: string) {
  const index = draft.value.statutory_ids.indexOf(id)
  if (index >= 0) draft.value.statutory_ids.splice(index, 1)
  else draft.value.statutory_ids.push(id)
}

function toggleContract(id: string) {
  const key = id as keyof ContractSelection
  draft.value.contract[key] = !draft.value.contract[key]
}

function toggleTech(id: string) {
  const key = id as keyof TechSelection
  draft.value.tech[key] = !draft.value.tech[key]
}

function isTechOn(id: string) {
  return draft.value.tech[id as keyof TechSelection]
}

function setPrompt(value: PromptLevel) {
  draft.value.reliance.prompted = value
}

function setLossType(value: string) {
  draft.value.loss_type = value as LossTypeId
}

function setScenario(value: string) {
  draft.value.scenario = value as ScenarioId
}

function setForeseeability(value: string) {
  draft.value.causation.foreseeability = value as ForeseeabilityLevel
}

function backToEdit() {
  store.clearReport()
  step.value = 0
  scrollTop()
}

function restart() {
  store.resetAll()
  step.value = 0
  scrollTop()
}

function techWeight(id: string) {
  const weights = options.value?.scenario_weights[draft.value.scenario] ?? {}
  return Math.round((weights[id] ?? 0) * 100)
}

function isContractOn(id: string) {
  return draft.value.contract[id as keyof ContractSelection]
}

onMounted(() => store.ensureOptions())
</script>

<template>
  <div class="page triage-page">
    <header class="page-head">
      <div>
        <span class="eyebrow">INTELLIGENT TRIAGE / 四步审查</span>
        <h1>{{ store.report ? '平台过错审查报告' : '智能分诊向导' }}</h1>
        <p>
          {{
            store.report
              ? '报告由规则引擎依据三层注意义务与四步审查框架生成，可逐项回溯、打印与导出。'
              : '将案件事实转译为结构化要素，按「损失—义务—违反—因果」逐步过滤，生成可核验的过错审查结论。'
          }}
        </p>
      </div>
      <div class="head-actions no-print">
        <span v-if="!store.report" class="head-tip">
          <AppIcon name="spark" :size="14" />
          演示数据仅存于本机
        </span>
        <button v-if="!store.report" class="btn btn-secondary" :disabled="store.loading" @click="loadSample">
          <AppIcon name="archive" :size="15" />
          载入首案示例
        </button>
      </div>
    </header>

    <div v-if="store.error" class="alert page-alert">
      <AppIcon name="alert" :size="16" />
      {{ store.error }}
    </div>

    <!-- ------------------------------ 报告视图 ------------------------------ -->
    <ResultReport
      v-if="store.report"
      :report="store.report"
      @back="backToEdit"
      @restart="restart"
    />

    <!-- ------------------------------ 向导 ------------------------------ -->
    <div v-else-if="options" class="wizard panel fade-up">
      <header class="wizard-head">
        <ol class="wizard-steps">
          <li
            v-for="(item, index) in options.review_steps"
            :key="item.id"
            :class="{ 'is-active': step === index, 'is-done': step > index }"
            @click="goStep(index)"
          >
            <span class="ws-dot">
              <AppIcon v-if="step > index" name="check" :size="12" />
              <template v-else>{{ item.index }}</template>
            </span>
            <span class="ws-copy">
              <strong>{{ item.name }}</strong>
              <small>{{ item.en }}</small>
            </span>
            <span v-if="index < options.review_steps.length - 1" class="ws-line"></span>
          </li>
        </ol>
      </header>

      <div class="wizard-body">
        <form class="wizard-form" @submit.prevent="next">
          <div class="form-head">
            <span class="form-step">STEP {{ String(step + 1).padStart(2, '0') }}</span>
            <h2>{{ currentStep?.name }}</h2>
            <p>{{ currentStep?.description }}</p>
          </div>

          <!-- STEP 1 损失甄别 -->
          <section v-if="step === 0" class="form-section">
            <div class="form-grid">
              <div class="field">
                <label class="field-label" for="case-name">
                  案件名称
                  <span class="field-hint">用于报告标识</span>
                </label>
                <input
                  id="case-name"
                  v-model="draft.case_name"
                  class="input"
                  placeholder="如：某高校报考信息问答致误案"
                />
              </div>
              <div class="field">
                <label class="field-label" for="loss-amount">
                  损失数额（元）
                  <span class="field-hint">可留空</span>
                </label>
                <input
                  id="loss-amount"
                  v-model.number="draft.loss_amount"
                  class="input"
                  type="number"
                  min="0"
                  placeholder="如：48000"
                />
              </div>
            </div>

            <div class="field">
              <span class="field-label">
                应用场景
                <span class="field-hint">决定技术可行性的基准阈值</span>
              </span>
              <div class="scenario-grid">
                <button
                  v-for="item in options.scenarios"
                  :key="item.id"
                  type="button"
                  class="scenario-card"
                  :class="{ 'is-active': draft.scenario === item.id }"
                  @click="setScenario(item.id)"
                >
                  <span class="scenario-risk" :class="`risk-${item.risk}`">{{ item.risk_label }}</span>
                  <strong>{{ item.name }}</strong>
                  <p>{{ item.description }}</p>
                </button>
              </div>
            </div>

            <div class="field">
              <span class="field-label">
                损失类型
                <span class="field-hint">弱保护结构决定后续证明重心</span>
              </span>
              <div class="loss-grid">
                <button
                  v-for="item in options.loss_types"
                  :key="item.id"
                  type="button"
                  class="loss-card"
                  :class="{ 'is-active': draft.loss_type === item.id }"
                  @click="setLossType(item.id)"
                >
                  <span class="loss-tag">{{ item.tag }}</span>
                  <strong>{{ item.name }}</strong>
                  <p>{{ item.description }}</p>
                </button>
              </div>
            </div>

            <div class="field">
              <label class="field-label" for="loss-desc">
                事实描述
                <span class="field-hint">建议简述信赖经过与损失形成过程</span>
              </label>
              <textarea
                id="loss-desc"
                v-model="draft.loss_description"
                class="textarea"
                placeholder="用户因何问题使用生成式 AI、模型输出了何种错误内容、用户如何据以决策并遭受何种损失……"
              ></textarea>
            </div>
          </section>

          <!-- STEP 2 义务识别 -->
          <section v-else-if="step === 1" class="form-section">
            <div class="layer-tabs">
              <button
                v-for="layer in layers"
                :key="layer.id"
                type="button"
                class="layer-tab"
                :class="{ 'is-active': expandedLayer === layer.id }"
                @click="expandedLayer = layer.id"
              >
                <span class="serif">{{ layer.index }}</span>
                {{ layer.name }}
                <small>{{ layer.items.length }}</small>
              </button>
            </div>

            <template v-for="layer in layers" :key="layer.id">
              <div v-if="expandedLayer === layer.id" class="layer-form">
                <div class="layer-note">
                  <AppIcon name="shield" :size="15" />
                  <div>
                    <strong>{{ layer.question }}</strong>
                    <p>{{ layer.principle }}</p>
                  </div>
                </div>

                <div v-if="layer.id === 'statutory'" class="statutory-grid">
                  <button
                    v-for="item in layer.items"
                    :key="item.id"
                    type="button"
                    class="duty-option"
                    :class="{ 'is-active': draft.statutory_ids.includes(item.id) }"
                    @click="toggleStatutory(item.id)"
                  >
                    <span class="duty-check">
                      <AppIcon v-if="draft.statutory_ids.includes(item.id)" name="check" :size="11" />
                    </span>
                    <span class="duty-option-body">
                      <span class="duty-option-code">{{ item.code }}</span>
                      <strong>{{ item.title }}</strong>
                      <span class="duty-option-nature" :class="item.nature">{{ item.nature_label }}</span>
                      <p>{{ item.note }}</p>
                    </span>
                  </button>
                </div>

                <div v-else-if="layer.id === 'contract'" class="contract-list">
                  <button
                    v-for="item in layer.items"
                    :key="item.id"
                    type="button"
                    class="contract-row"
                    :class="{ 'is-active': isContractOn(item.id) }"
                    @click="toggleContract(item.id)"
                  >
                    <span class="duty-check">
                      <AppIcon v-if="isContractOn(item.id)" name="check" :size="11" />
                    </span>
                    <span class="contract-main">
                      <span class="duty-option-code">{{ item.code }}</span>
                      <strong>{{ item.title }}</strong>
                      <p>{{ item.summary }}</p>
                      <span class="duty-option-nature" :class="item.nature">{{ item.nature_label }}</span>
                    </span>
                    <span class="switch" :class="{ 'is-on': isContractOn(item.id) }"></span>
                  </button>
                </div>

                <div v-else class="tech-grid">
                  <button
                    v-for="measure in techMeasures"
                    :key="measure.id"
                    type="button"
                    class="tech-option"
                    :class="{ 'is-active': isTechOn(measure.id) }"
                    @click="toggleTech(measure.id)"
                  >
                    <span class="duty-check">
                      <AppIcon v-if="isTechOn(measure.id)" name="check" :size="11" />
                    </span>
                    <span>
                      <strong>{{ measure.name }}</strong>
                      <p>{{ measure.description }}</p>
                      <span class="tech-meta">
                        场景权重 {{ techWeight(measure.id) }}%
                        <i>·</i>
                        {{ measure.short }}
                      </span>
                    </span>
                  </button>
                </div>
              </div>
            </template>

            <div class="selection-bar">
              <span>已选：法定 {{ selectedStatutory }} 条 · 合同 {{ selectedContract }} 项 · 技术 {{ selectedTech }} 项</span>
              <span class="selection-hint">可跨层组合，系统将自动计算可转化强度</span>
            </div>
          </section>

          <!-- STEP 3 违反判断 -->
          <section v-else-if="step === 2" class="form-section">
            <div class="field">
              <span class="field-label">
                显著提示说明的履行方式
                <span class="field-hint">首案确立的核心义务</span>
              </span>
              <div class="prompt-grid">
                <button
                  v-for="item in promptOptions"
                  :key="item.id"
                  type="button"
                  class="prompt-card"
                  :class="{ 'is-active': draft.reliance.prompted === item.id }"
                  @click="setPrompt(item.id)"
                >
                  <strong>{{ item.name }}</strong>
                  <span>{{ item.desc }}</span>
                </button>
              </div>
            </div>

            <div class="coverage-card">
              <div class="coverage-head">
                <div>
                  <span class="coverage-kicker">TECH COVERAGE / {{ selectedScenario?.name }}</span>
                  <h3>技术措施覆盖度</h3>
                </div>
                <span class="chip" :class="coverage.score >= coverage.threshold ? 'chip-jade' : 'chip-red'">
                  {{ coverage.score >= coverage.threshold ? '达到场景基准' : '低于场景基准' }}
                </span>
              </div>
              <div class="coverage-body">
                <div class="coverage-value">
                  <strong>{{ coverage.score }}</strong>
                  <span>%</span>
                  <small>加权覆盖</small>
                </div>
                <div class="coverage-main">
                  <div class="coverage-meter">
                    <div class="meter" :class="{ 'meter-red': coverage.score < coverage.threshold }">
                      <span :style="{ width: `${Math.min(coverage.score, 100)}%` }"></span>
                    </div>
                    <i :style="{ left: `${Math.min(coverage.threshold, 100)}%` }">
                      <em>阈值 {{ coverage.threshold }}%</em>
                    </i>
                  </div>
                  <div class="coverage-scale">
                    <span>0</span>
                    <span>场景化技术基准</span>
                    <span>100</span>
                  </div>
                  <p class="coverage-note">
                    系统按「{{ selectedScenario?.name }}」场景权重计算。勾选左侧技术措施会实时更新覆盖度；
                    若平台作出可靠性特别承诺，阈值自动上调 8 个百分点。
                  </p>
                </div>
              </div>
              <div v-if="coverage.gapNames.length" class="gap-row">
                <span>主要缺口</span>
                <div class="gap-tags">
                  <span v-for="name in coverage.gapNames.slice(0, 6)" :key="name">{{ name }}</span>
                </div>
              </div>
            </div>

            <div class="calc-note">
              <AppIcon name="flow" :size="15" />
              <p>
                违反判断不采取「全有或全无」模式，而是以措施覆盖度与场景阈值的差距为核心，
                并叠加显著提示、人工复核等因素综合衡量。
              </p>
            </div>
          </section>

          <!-- STEP 4 因果过滤 -->
          <section v-else class="form-section">
            <div class="toggle-list">
              <div class="toggle-row">
                <div>
                  <strong>用户已实际信赖生成内容</strong>
                  <p>信赖是纯粹经济损失因果链条的事实起点。</p>
                </div>
                <button
                  type="button"
                  class="switch"
                  :class="{ 'is-on': draft.reliance.user_relied }"
                  @click="draft.reliance.user_relied = !draft.reliance.user_relied"
                ></button>
              </div>
              <div class="toggle-row">
                <div>
                  <strong>用户具备核实条件</strong>
                  <p>平台提供来源标注、官方渠道链接等，将影响信赖合理性与与有过失。</p>
                </div>
                <button
                  type="button"
                  class="switch"
                  :class="{ 'is-on': draft.reliance.verification_possible }"
                  @click="draft.reliance.verification_possible = !draft.reliance.verification_possible"
                ></button>
              </div>
              <div class="toggle-row">
                <div>
                  <strong>存在中断因果的介入因素</strong>
                  <p>如第三人推荐、用户自身重大过失等后续行为介入。</p>
                </div>
                <button
                  type="button"
                  class="switch"
                  :class="{ 'is-on': draft.causation.intervening_factor }"
                  @click="draft.causation.intervening_factor = !draft.causation.intervening_factor"
                ></button>
              </div>
            </div>

            <div class="field">
              <span class="field-label">
                损害的可预见性
                <span class="field-hint">限定责任范围的关键变量</span>
              </span>
              <div class="foresee-grid">
                <button
                  v-for="item in options.foreseeability_options"
                  :key="item.id"
                  type="button"
                  class="foresee-card"
                  :class="{ 'is-active': draft.causation.foreseeability === item.id }"
                  @click="setForeseeability(item.id)"
                >
                  <strong>{{ item.name }}</strong>
                  <p>{{ item.description }}</p>
                </button>
              </div>
            </div>

            <div class="field">
              <label class="field-label" for="triage-notes">
                补充说明
                <span class="field-hint">可记录证据线索与争议点</span>
              </label>
              <textarea
                id="triage-notes"
                v-model="draft.notes"
                class="textarea"
                placeholder="如：平台已在对话页顶部标注「内容可能不准确」，但未提供来源；用户曾查询官方渠道未果……"
              ></textarea>
            </div>

            <div class="summary-strip">
              <div>
                <span>当前审查摘要</span>
                <strong>{{ selectedScenario?.name }} · {{ draft.case_name || '未命名案件' }}</strong>
              </div>
              <div class="summary-metrics">
                <span>法定 {{ selectedStatutory }}</span>
                <span>合同 {{ selectedContract }}</span>
                <span>技术 {{ coverage.score }}%</span>
              </div>
            </div>
          </section>

          <div v-if="stepError" class="alert form-alert">
            <AppIcon name="alert" :size="15" />
            {{ stepError }}
          </div>
        </form>

        <!-- 侧边提示 -->
        <aside class="wizard-aside">
          <div class="aside-card">
            <span class="aside-kicker">STEP {{ String(step + 1).padStart(2, '0') }} / 04</span>
            <h3>{{ currentStep?.name }}</h3>
            <p class="aside-question">「{{ currentStep?.question }}」</p>
            <div class="aside-divider"></div>
            <ul class="aside-points">
              <li v-for="point in activeAside.points" :key="point">{{ point }}</li>
            </ul>
            <blockquote class="aside-quote">
              {{ activeAside.quote }}
              <cite>{{ activeAside.source }}</cite>
            </blockquote>
          </div>

          <div class="aside-progress">
            <div class="aside-progress-head">
              <span>审查进度</span>
              <span>{{ Math.round(((step + 1) / 4) * 100) }}%</span>
            </div>
            <div class="meter"><span :style="{ width: `${((step + 1) / 4) * 100}%` }"></span></div>
            <div class="aside-progress-steps">
              <span v-for="(item, index) in options.review_steps" :key="item.id" :class="{ done: index <= step }">
                {{ item.index }}
              </span>
            </div>
          </div>

          <div class="aside-outline">
            <span class="aside-kicker">FRAMEWORK OUTPUT</span>
            <p>{{ currentStep?.output }}</p>
            <small>{{ currentStep?.detail }}</small>
          </div>
        </aside>
      </div>

      <footer class="wizard-foot">
        <span class="foot-note">
          <AppIcon name="shield" :size="13" />
          数据仅保存在本地浏览器 · 不连接数据库
        </span>
        <div class="foot-actions">
          <button v-if="step > 0" type="button" class="btn btn-ghost" @click="previous">
            <AppIcon name="arrow-left" :size="15" />
            上一步
          </button>
          <button type="button" class="btn btn-primary" :disabled="store.loading" @click="next">
            <template v-if="store.loading">正在生成审查报告…</template>
            <template v-else>
              {{ step === 3 ? '生成审查报告' : '下一步' }}
              <AppIcon :name="step === 3 ? 'spark' : 'arrow-right'" :size="15" />
            </template>
          </button>
        </div>
      </footer>
    </div>

    <div v-else class="skeleton" style="height: 560px"></div>
  </div>
</template>

<style scoped>
.triage-page {
  max-width: 1280px;
}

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
  align-items: center;
  gap: 14px;
  flex: none;
}

.head-tip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 10px;
  color: var(--ink-400);
}

.page-alert {
  margin-bottom: 16px;
}

/* ------------------------------ 向导框架 ------------------------------ */

.wizard {
  overflow: hidden;
}

.wizard-head {
  padding: 20px 28px;
  border-bottom: 1px solid var(--line);
  background: linear-gradient(180deg, rgba(239, 229, 209, 0.24), transparent);
}

.wizard-steps {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0;
}

.wizard-steps li {
  position: relative;
  display: flex;
  align-items: center;
  gap: 11px;
  padding-right: 20px;
  cursor: pointer;
}

.ws-dot {
  display: grid;
  place-items: center;
  flex: none;
  width: 32px;
  height: 32px;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  font-family: var(--font-serif);
  font-size: 11px;
  color: var(--ink-400);
  background: var(--paper-raised);
  transition: all 0.22s var(--ease);
}

.wizard-steps li.is-active .ws-dot {
  color: #f7f2e6;
  border-color: var(--ink-800);
  background: var(--ink-800);
  box-shadow: 0 6px 14px -8px rgba(14, 32, 51, 0.8);
}

.wizard-steps li.is-done .ws-dot {
  color: var(--jade);
  border-color: rgba(62, 107, 89, 0.4);
  background: var(--jade-soft);
}

.ws-copy {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
}

.ws-copy strong {
  font-family: var(--font-serif);
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-700);
}

.wizard-steps li.is-active .ws-copy strong {
  color: var(--ink-900);
}

.ws-copy small {
  margin-top: 2px;
  font-size: 7.5px;
  letter-spacing: 0.1em;
  color: var(--ink-300);
}

.ws-line {
  position: absolute;
  right: 14px;
  width: calc(100% - 170px);
  height: 1px;
  background: var(--line);
}

.wizard-steps li:last-child .ws-line {
  display: none;
}

/* ------------------------------ 主体 ------------------------------ */

.wizard-body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 292px;
  gap: 30px;
  padding: 30px 28px;
}

.form-head {
  margin-bottom: 24px;
}

.form-step {
  font-family: var(--font-mono);
  font-size: 8.5px;
  letter-spacing: 0.16em;
  color: var(--gold-deep);
}

.form-head h2 {
  margin: 5px 0 5px;
  font-size: 23px;
}

.form-head p {
  font-size: 11.5px;
  color: var(--muted);
}

.form-section {
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.form-grid {
  display: grid;
  grid-template-columns: 1.3fr 0.7fr;
  gap: 16px;
}

/* 场景 */

.scenario-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 8px;
}

.scenario-card {
  position: relative;
  padding: 13px 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  text-align: left;
  background: var(--paper-raised);
  transition: all 0.18s var(--ease);
}

.scenario-card:hover {
  border-color: var(--line-strong);
  background: #fff;
}

.scenario-card.is-active {
  border-color: var(--ink-700);
  background: #fff;
  box-shadow: inset 0 0 0 1px var(--ink-700);
}

.scenario-risk {
  display: block;
  margin-bottom: 6px;
  font-size: 8px;
  letter-spacing: 0.02em;
  color: var(--jade);
}

.scenario-risk.risk-high {
  color: var(--red);
}

.scenario-risk.risk-medium {
  color: var(--amber);
}

.scenario-card strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ink-900);
  line-height: 1.35;
}

.scenario-card p {
  margin-top: 4px;
  font-size: 9px;
  line-height: 1.55;
  color: var(--muted);
}

/* 损失类型 */

.loss-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.loss-card {
  position: relative;
  padding: 15px 16px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  text-align: left;
  background: var(--paper-raised);
  transition: all 0.18s var(--ease);
}

.loss-card:hover {
  border-color: var(--line-strong);
  background: #fff;
}

.loss-card.is-active {
  border-color: var(--red);
  background: #fff;
  box-shadow: inset 0 0 0 1px rgba(166, 59, 42, 0.75);
}

.loss-tag {
  display: inline-block;
  margin-bottom: 7px;
  padding: 2px 7px;
  border-radius: 3px;
  font-size: 8.5px;
  color: var(--gold-deep);
  background: var(--gold-soft);
}

.loss-card.is-active .loss-tag {
  color: var(--red);
  background: var(--red-soft);
}

.loss-card strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 14px;
  color: var(--ink-900);
}

.loss-card p {
  margin-top: 4px;
  font-size: 10px;
  line-height: 1.6;
  color: var(--muted);
}

/* 第二步 */

.layer-tabs {
  display: flex;
  gap: 6px;
  padding: 4px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: var(--paper-deep);
}

.layer-tab {
  display: flex;
  align-items: center;
  gap: 7px;
  flex: 1;
  justify-content: center;
  height: 36px;
  border-radius: 4px;
  font-size: 11.5px;
  color: var(--ink-500);
  transition: all 0.18s var(--ease);
}

.layer-tab .serif {
  font-size: 11px;
  color: var(--gold-deep);
}

.layer-tab small {
  display: grid;
  place-items: center;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  font-size: 8px;
  background: rgba(23, 41, 58, 0.07);
}

.layer-tab.is-active {
  color: var(--ink-900);
  background: #fff;
  box-shadow: 0 1px 3px rgba(23, 41, 58, 0.12);
}

.layer-form {
  animation: fade-up 0.3s var(--ease) both;
}

.layer-note {
  display: flex;
  gap: 10px;
  margin-bottom: 14px;
  padding: 12px 14px;
  border: 1px dashed rgba(176, 141, 87, 0.4);
  border-radius: var(--radius-sm);
  background: rgba(239, 229, 209, 0.26);
  color: var(--gold-deep);
}

.layer-note strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 12px;
  color: var(--ink-800);
}

.layer-note p {
  margin-top: 2px;
  font-size: 10px;
  color: var(--text-soft);
}

.statutory-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.duty-option {
  display: flex;
  gap: 11px;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  text-align: left;
  background: var(--paper-raised);
  transition: all 0.18s var(--ease);
}

.duty-option:hover {
  border-color: var(--line-strong);
  background: #fff;
}

.duty-option.is-active {
  border-color: var(--ink-700);
  background: #fff;
  box-shadow: inset 0 0 0 1px var(--ink-700);
}

.duty-check {
  display: grid;
  place-items: center;
  flex: none;
  width: 18px;
  height: 18px;
  margin-top: 2px;
  border: 1px solid var(--line-strong);
  border-radius: 3px;
  color: #fff;
  background: #fff;
  transition: all 0.18s var(--ease);
}

.duty-option.is-active .duty-check,
.tech-option.is-active .duty-check,
.contract-row.is-active .duty-check {
  border-color: var(--ink-800);
  background: var(--ink-800);
}

.duty-option-body {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.duty-option-code {
  font-family: var(--font-serif);
  font-size: 9px;
  letter-spacing: 0.04em;
  color: var(--gold-deep);
}

.duty-option strong {
  margin-top: 2px;
  font-family: var(--font-serif);
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ink-900);
}

.duty-option-nature {
  align-self: flex-start;
  margin-top: 5px;
  padding: 1px 6px;
  border-radius: 3px;
  font-size: 8px;
  color: var(--ink-500);
  background: var(--paper-deep);
}

.duty-option-nature.protective {
  color: var(--jade);
  background: var(--jade-soft);
}

.duty-option-nature.managerial {
  color: var(--amber);
  background: var(--amber-soft);
}

.duty-option-nature.aggravating {
  color: var(--red);
  background: var(--red-soft);
}

.duty-option p {
  margin-top: 5px;
  font-size: 9.5px;
  line-height: 1.6;
  color: var(--muted);
}

.contract-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.contract-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 13px 15px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  text-align: left;
  background: var(--paper-raised);
  transition: all 0.18s var(--ease);
}

.contract-row:hover {
  border-color: var(--line-strong);
  background: #fff;
}

.contract-row.is-active {
  border-color: var(--ink-700);
  background: #fff;
}

.contract-main {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.contract-main strong {
  font-family: var(--font-serif);
  font-size: 12.5px;
  color: var(--ink-900);
}

.contract-main p {
  margin-top: 2px;
  font-size: 9.5px;
  color: var(--muted);
}

.contract-row .switch {
  flex: none;
  pointer-events: none;
}

.tech-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.tech-option {
  display: flex;
  gap: 10px;
  padding: 12px 13px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  text-align: left;
  background: var(--paper-raised);
  transition: all 0.18s var(--ease);
}

.tech-option:hover {
  border-color: var(--line-strong);
  background: #fff;
}

.tech-option.is-active {
  border-color: var(--ink-700);
  background: #fff;
}

.tech-option strong {
  font-family: var(--font-serif);
  font-size: 12px;
  color: var(--ink-900);
}

.tech-option p {
  margin-top: 2px;
  font-size: 9px;
  line-height: 1.55;
  color: var(--muted);
}

.tech-meta {
  display: inline-block;
  margin-top: 4px;
  font-family: var(--font-mono);
  font-size: 8px;
  color: var(--ink-300);
}

.tech-meta i {
  margin: 0 4px;
  font-style: normal;
}

.selection-bar {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 14px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  font-size: 9.5px;
  color: var(--ink-500);
  background: rgba(244, 239, 228, 0.6);
}

.selection-hint {
  color: var(--ink-300);
}

/* 第三步 */

.prompt-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.prompt-card {
  padding: 13px 15px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  text-align: left;
  background: var(--paper-raised);
  transition: all 0.18s var(--ease);
}

.prompt-card:hover {
  border-color: var(--line-strong);
  background: #fff;
}

.prompt-card.is-active {
  border-color: var(--ink-700);
  background: #fff;
  box-shadow: inset 0 0 0 1px var(--ink-700);
}

.prompt-card strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 13px;
  color: var(--ink-900);
}

.prompt-card span {
  display: block;
  margin-top: 3px;
  font-size: 9.5px;
  color: var(--muted);
}

.coverage-card {
  padding: 22px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background:
    radial-gradient(440px 220px at 100% 0%, rgba(176, 141, 87, 0.1), transparent 65%),
    var(--paper-raised);
}

.coverage-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.coverage-kicker {
  font-family: var(--font-mono);
  font-size: 8px;
  letter-spacing: 0.12em;
  color: var(--gold-deep);
}

.coverage-head h3 {
  margin-top: 3px;
  font-size: 17px;
}

.coverage-body {
  display: flex;
  align-items: center;
  gap: 24px;
  margin-top: 16px;
}

.coverage-value {
  display: flex;
  align-items: baseline;
  flex: none;
  padding-right: 24px;
  border-right: 1px solid var(--line);
}

.coverage-value strong {
  font-family: var(--font-serif);
  font-size: 54px;
  font-weight: 600;
  line-height: 1;
  color: var(--ink-900);
}

.coverage-value > span {
  margin-left: 2px;
  font-size: 14px;
  color: var(--gold-deep);
}

.coverage-value small {
  align-self: flex-end;
  margin-left: 5px;
  font-size: 9px;
  color: var(--muted);
}

.coverage-main {
  flex: 1;
}

.coverage-meter {
  position: relative;
  padding: 2px 0 18px;
}

.coverage-meter i {
  position: absolute;
  top: -3px;
  width: 1px;
  height: 12px;
  background: var(--ink-800);
}

.coverage-meter i em {
  position: absolute;
  top: 13px;
  left: 50%;
  transform: translateX(-50%);
  font-style: normal;
  font-size: 8px;
  white-space: nowrap;
  color: var(--ink-600);
}

.coverage-scale {
  display: flex;
  justify-content: space-between;
  font-size: 8px;
  color: var(--ink-300);
}

.coverage-note {
  margin-top: 8px;
  font-size: 9.5px;
  line-height: 1.65;
  color: var(--muted);
}

.gap-row {
  display: flex;
  gap: 12px;
  margin-top: 16px;
  padding-top: 13px;
  border-top: 1px dashed var(--line);
}

.gap-row > span {
  flex: none;
  font-size: 9px;
  color: var(--muted);
}

.gap-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.gap-tags span {
  padding: 2px 7px;
  border-radius: 3px;
  font-size: 8.5px;
  color: var(--red);
  background: var(--red-soft);
}

.calc-note {
  display: flex;
  gap: 10px;
  padding: 13px 15px;
  border-left: 2px solid var(--gold);
  background: rgba(239, 229, 209, 0.28);
  color: var(--gold-deep);
}

.calc-note p {
  font-size: 10px;
  line-height: 1.7;
  color: var(--text-soft);
}

/* 第四步 */

.toggle-list {
  display: flex;
  flex-direction: column;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.toggle-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 14px 16px;
  background: var(--paper-raised);
}

.toggle-row + .toggle-row {
  border-top: 1px solid var(--line);
}

.toggle-row strong {
  font-size: 12px;
  color: var(--ink-800);
}

.toggle-row p {
  margin-top: 2px;
  font-size: 9.5px;
  color: var(--muted);
}

.foresee-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.foresee-card {
  padding: 13px 15px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  text-align: left;
  background: var(--paper-raised);
  transition: all 0.18s var(--ease);
}

.foresee-card:hover {
  border-color: var(--line-strong);
  background: #fff;
}

.foresee-card.is-active {
  border-color: var(--ink-700);
  background: #fff;
  box-shadow: inset 0 0 0 1px var(--ink-700);
}

.foresee-card strong {
  font-family: var(--font-serif);
  font-size: 13px;
  color: var(--ink-900);
}

.foresee-card p {
  margin-top: 3px;
  font-size: 9.5px;
  line-height: 1.6;
  color: var(--muted);
}

.summary-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 16px;
  border: 1px solid rgba(176, 141, 87, 0.35);
  border-radius: var(--radius-sm);
  background: var(--gold-soft);
}

.summary-strip span {
  display: block;
  font-size: 8.5px;
  letter-spacing: 0.06em;
  color: var(--gold-deep);
}

.summary-strip strong {
  display: block;
  margin-top: 2px;
  font-family: var(--font-serif);
  font-size: 13px;
  color: var(--ink-900);
}

.summary-metrics {
  display: flex;
  gap: 14px;
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--ink-600);
}

.form-alert {
  margin-top: 18px;
}

/* ------------------------------ 侧栏 ------------------------------ */

.wizard-aside {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding-left: 26px;
  border-left: 1px solid var(--line);
}

.aside-card {
  padding: 18px;
  border: 1px solid rgba(207, 174, 116, 0.3);
  border-radius: var(--radius);
  background:
    radial-gradient(300px 180px at 100% 0%, rgba(176, 141, 87, 0.13), transparent 65%),
    linear-gradient(160deg, #fbf7ee, #f6f0e3);
}

.aside-kicker {
  font-family: var(--font-mono);
  font-size: 8px;
  letter-spacing: 0.14em;
  color: var(--gold-deep);
}

.aside-card h3 {
  margin: 6px 0 4px;
  font-size: 17px;
}

.aside-question {
  font-family: var(--font-serif);
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--ink-600);
}

.aside-divider {
  height: 1px;
  margin: 13px 0;
  background: rgba(176, 141, 87, 0.28);
}

.aside-points {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.aside-points li {
  position: relative;
  padding-left: 13px;
  font-size: 10px;
  color: var(--text-soft);
}

.aside-points li::before {
  content: '';
  position: absolute;
  top: 7px;
  left: 0;
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--gold);
}

.aside-quote {
  margin-top: 15px;
  padding: 11px 12px;
  border-left: 2px solid var(--red);
  font-family: var(--font-serif);
  font-size: 10px;
  line-height: 1.7;
  color: var(--ink-600);
  background: rgba(255, 253, 248, 0.72);
}

.aside-quote cite {
  display: block;
  margin-top: 5px;
  font-family: var(--font-sans);
  font-style: normal;
  font-size: 8px;
  color: var(--ink-300);
}

.aside-progress {
  padding: 16px 18px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--paper-raised);
}

.aside-progress-head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 9.5px;
  color: var(--ink-500);
}

.aside-progress-head span:last-child {
  font-family: var(--font-mono);
  color: var(--gold-deep);
}

.aside-progress-steps {
  display: flex;
  justify-content: space-between;
  margin-top: 10px;
}

.aside-progress-steps span {
  display: grid;
  place-items: center;
  width: 20px;
  height: 20px;
  border: 1px solid var(--line);
  border-radius: 50%;
  font-family: var(--font-serif);
  font-size: 8px;
  color: var(--ink-300);
}

.aside-progress-steps span.done {
  color: var(--gold-deep);
  border-color: rgba(176, 141, 87, 0.45);
  background: var(--gold-soft);
}

.aside-outline {
  padding: 16px 18px;
  border: 1px dashed var(--line-strong);
  border-radius: var(--radius);
}

.aside-outline p {
  margin-top: 5px;
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: var(--ink-800);
}

.aside-outline small {
  display: block;
  margin-top: 5px;
  font-size: 9px;
  line-height: 1.6;
  color: var(--muted);
}

/* ------------------------------ 底部 ------------------------------ */

.wizard-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 16px 28px;
  border-top: 1px solid var(--line);
  background: rgba(244, 239, 228, 0.55);
}

.foot-note {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 9px;
  color: var(--ink-400);
}

.foot-actions {
  display: flex;
  gap: 8px;
}

/* ------------------------------ 响应式 ------------------------------ */

@media (max-width: 1180px) {
  .wizard-body {
    grid-template-columns: 1fr;
  }

  .wizard-aside {
    display: grid;
    grid-template-columns: 1fr 1fr;
    padding-left: 0;
    padding-top: 20px;
    border-top: 1px solid var(--line);
    border-left: none;
  }

  .aside-outline {
    display: none;
  }

  .scenario-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 860px) {
  .page-head {
    flex-direction: column;
    align-items: flex-start;
  }

  .wizard-head {
    padding: 16px 18px;
    overflow-x: auto;
  }

  .wizard-steps {
    min-width: 560px;
  }

  .wizard-body {
    padding: 22px 18px;
  }

  .form-grid,
  .loss-grid,
  .statutory-grid,
  .tech-grid,
  .prompt-grid,
  .foresee-grid {
    grid-template-columns: 1fr;
  }

  .scenario-grid {
    grid-template-columns: 1fr 1fr;
  }

  .wizard-aside {
    grid-template-columns: 1fr;
  }

  .coverage-body {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .coverage-value {
    padding-right: 0;
    border-right: none;
  }

  .wizard-foot {
    flex-direction: column;
    align-items: flex-start;
  }

  .selection-bar {
    flex-direction: column;
  }
}
</style>
