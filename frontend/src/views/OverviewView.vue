<script setup lang="ts">
import { onMounted, ref } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import { fetchFramework, fetchOverview } from '@/api/project'
import type { DutyLayer, ProjectOverview, ReviewStep } from '@/types'

const overview = ref<ProjectOverview | null>(null)
const layers = ref<DutyLayer[]>([])
const steps = ref<ReviewStep[]>([])
const expanded = ref<string>('statutory')
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    const [overviewData, frameworkData] = await Promise.all([fetchOverview(), fetchFramework()])
    overview.value = overviewData
    layers.value = frameworkData.layers
    steps.value = frameworkData.steps
  } catch (cause) {
    error.value = (cause as Error).message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="page overview">
    <div v-if="loading" class="loading-grid">
      <div class="skeleton" style="height: 340px"></div>
      <div class="skeleton" style="height: 340px"></div>
    </div>

    <div v-else-if="error" class="empty panel">
      <strong>暂时无法载入项目数据</strong>
      {{ error }}
    </div>

    <template v-else-if="overview">
      <!-- ------------------------------ HERO ------------------------------ -->
      <section class="hero fade-up">
        <div class="hero-copy">
          <span class="eyebrow">{{ overview.program }}</span>
          <h1>
            AI 幻觉致纯粹经济损失的<br />
            <em>平台过错认定</em>研究
          </h1>
          <p class="hero-lede">{{ overview.description }}</p>
          <div class="hero-meta">
            <span class="meta-item"><i>负责人</i>{{ overview.leader }}</span>
            <span class="meta-divider"></span>
            <span class="meta-item"><i>指导教师</i>{{ overview.advisor }}</span>
            <span class="chip chip-gold">{{ overview.discipline }}</span>
          </div>
          <div class="hero-actions">
            <RouterLink to="/triage" class="btn btn-primary">
              开始智能分诊
              <AppIcon name="arrow-right" :size="16" />
            </RouterLink>
            <RouterLink to="/knowledge" class="btn btn-secondary">浏览离线知识库</RouterLink>
          </div>
          <div class="hero-keywords">
            <span v-for="keyword in overview.keywords" :key="keyword"># {{ keyword }}</span>
          </div>
        </div>

        <aside class="engine-card">
          <span class="engine-stamp">DEMO<br />演示</span>
          <header class="engine-head">
            <span>CASE REVIEW / ENGINE</span>
            <span class="engine-dot"></span>
            <span>v1.0</span>
          </header>
          <div class="engine-title">
            <span class="serif">四步审查</span>
            <small>PLATFORM FAULT ASSESSMENT</small>
          </div>
          <div class="engine-body">
            <ol class="engine-steps">
              <li v-for="step in steps" :key="step.id">
                <span class="engine-num">{{ step.index }}</span>
                <span class="engine-name">{{ step.name }}</span>
                <span class="engine-line"></span>
              </li>
            </ol>
            <div class="engine-gauge">
              <div class="gauge-head">
                <span>义务锚定 → 因果过滤</span>
                <span class="serif">3 LAYERS</span>
              </div>
              <div class="gauge-track">
                <span style="width: 62%"></span>
                <i style="left: 62%"></i>
              </div>
              <div class="gauge-scale">
                <span>弱保护</span><span>实质证成</span><span>责任范围</span>
              </div>
            </div>
          </div>
          <footer class="engine-foot">
            <span>教义学规则引擎 · 非法律意见</span>
            <span class="engine-code">LTC / 2026</span>
          </footer>
        </aside>
      </section>

      <!-- ------------------------------ 数据带 ------------------------------ -->
      <section class="stat-band fade-up" style="animation-delay: 0.08s">
        <div v-for="stat in overview.stats" :key="stat.label" class="stat-cell">
          <div class="stat-value">
            {{ stat.value }}<small>{{ stat.unit }}</small>
          </div>
          <div class="stat-label">{{ stat.label }}</div>
          <div class="stat-note">{{ stat.note }}</div>
        </div>
        <div class="stat-quote">
          <AppIcon name="quote" :size="18" />
          <p>纯粹经济损失「须从被告是否违反注意义务进行判定」。</p>
          <span>杭州互联网法院 · 首例 AI 幻觉侵权案</span>
        </div>
      </section>

      <!-- ------------------------------ 四步框架 ------------------------------ -->
      <section class="section-block framework fade-up" style="animation-delay: 0.12s">
        <div class="section-head">
          <div>
            <span class="section-num">01 / FRAMEWORK</span>
            <h2>四步审查：从损害到责任</h2>
            <p>每一步均有可检验的判断内容，而非笼统的「综合认定」。</p>
          </div>
          <RouterLink to="/triage" class="text-link">
            在分诊中运行框架
            <AppIcon name="arrow-right" :size="14" />
          </RouterLink>
        </div>

        <div class="steps-grid">
          <article v-for="step in steps" :key="step.id" class="step-card">
            <div class="step-top">
              <span class="step-index serif">{{ step.index }}</span>
              <span class="step-tag">{{ step.en }}</span>
            </div>
            <h3>{{ step.name }}</h3>
            <p>{{ step.description }}</p>
            <div class="step-question">{{ step.question }}</div>
            <div class="step-output">
              <span>OUTPUT</span>
              {{ step.output }}
            </div>
          </article>
        </div>
      </section>

      <!-- ------------------------------ 三层义务 ------------------------------ -->
      <section class="section-block layers fade-up" style="animation-delay: 0.16s">
        <div class="section-head">
          <div>
            <span class="section-num">02 / THREE LAYERS</span>
            <h2>注意义务的三层递进结构</h2>
            <p>先解决「义务从哪里来」，再回答「是否违反」。点击卡片展开规范清单。</p>
          </div>
          <span class="chip">规范来源 → 场景要素 → 证明结构</span>
        </div>

        <div class="layer-list">
          <article
            v-for="layer in layers"
            :key="layer.id"
            class="layer-row"
            :class="{ 'is-open': expanded === layer.id }"
            @click="expanded = expanded === layer.id ? '' : layer.id"
          >
            <div class="layer-summary">
              <span class="layer-index serif">{{ layer.index }}</span>
              <div class="layer-title">
                <div class="layer-name-row">
                  <h3>{{ layer.name }}</h3>
                  <span class="layer-sub">{{ layer.subtitle }}</span>
                </div>
                <p>{{ layer.summary }}</p>
              </div>
              <div class="layer-meter">
                <div class="meter-head">
                  <span>{{ layer.conversion_label }}</span>
                  <span class="mono">{{ Math.round(layer.conversion * 100) }}%</span>
                </div>
                <div class="meter"><span :style="{ width: `${layer.conversion * 100}%` }"></span></div>
              </div>
              <span class="layer-toggle" :class="{ 'is-open': expanded === layer.id }">
                <AppIcon name="arrow-right" :size="16" />
              </span>
            </div>

            <div v-if="expanded === layer.id" class="layer-detail">
              <div class="layer-principle">
                <AppIcon name="shield" :size="15" />
                {{ layer.principle }}
              </div>
              <div class="duty-grid">
                <div v-for="item in layer.items" :key="item.id" class="duty-card">
                  <div class="duty-head">
                    <span class="duty-code">{{ item.code }}</span>
                    <span
                      class="duty-nature"
                      :class="{
                        protective: item.nature === 'protective',
                        managerial: item.nature === 'managerial',
                        framework: item.nature === 'framework',
                        aggravating: item.nature === 'aggravating',
                      }"
                    >
                      {{ item.nature_label }}
                    </span>
                  </div>
                  <strong>{{ item.title }}</strong>
                  <p>{{ item.summary }}</p>
                  <div class="duty-conv">
                    <span>可转化强度</span>
                    <div class="meter meter-jade"><span :style="{ width: `${item.convertibility * 100}%` }"></span></div>
                    <span class="mono">{{ Math.round(item.convertibility * 100) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </article>
        </div>
      </section>

      <!-- ------------------------------ 研究路线 + 入口 ------------------------------ -->
      <section class="research-grid fade-up" style="animation-delay: 0.2s">
        <div class="roadmap panel">
          <div class="roadmap-head">
            <span class="section-num">03 / ROADMAP</span>
            <h3>研究进度安排</h3>
          </div>
          <ol class="roadmap-list">
            <li v-for="item in overview.roadmap" :key="item.phase">
              <span class="roadmap-dot"></span>
              <div class="roadmap-content">
                <div class="roadmap-meta">
                  <span>{{ item.phase }}</span>
                  <span>{{ item.time }}</span>
                </div>
                <strong>{{ item.title }}</strong>
                <p>{{ item.content }}</p>
              </div>
            </li>
          </ol>
        </div>

        <div class="side-stack">
          <div class="quick-grid">
            <RouterLink to="/knowledge" class="quick-card">
              <span class="quick-icon"><AppIcon name="book" :size="19" /></span>
              <div>
                <strong>知识库检索</strong>
                <p>18 份法规、案例与学理文献，支持 RAG 式召回。</p>
              </div>
              <AppIcon name="arrow-right" :size="15" class="quick-arrow" />
            </RouterLink>
            <RouterLink to="/cases" class="quick-card">
              <span class="quick-icon"><AppIcon name="archive" :size="19" /></span>
              <div>
                <strong>类案评释</strong>
                <p>杭州首案说理结构与未竟之处的逐层拆解。</p>
              </div>
              <AppIcon name="arrow-right" :size="15" class="quick-arrow" />
            </RouterLink>
            <RouterLink to="/checklist" class="quick-card">
              <span class="quick-icon"><AppIcon name="checklist" :size="19" /></span>
              <div>
                <strong>要素清单</strong>
                <p>17 项可逐项核验的平台过错判断要素。</p>
              </div>
              <AppIcon name="arrow-right" :size="15" class="quick-arrow" />
            </RouterLink>
          </div>

          <div class="outcome-card">
            <span class="eyebrow">EXPECTED OUTPUT</span>
            <ul>
              <li v-for="item in overview.outcomes" :key="item">
                <AppIcon name="check" :size="13" />
                {{ item }}
              </li>
            </ul>
          </div>
        </div>
      </section>

      <footer class="overview-foot">
        <p>{{ overview.disclaimer }}</p>
        <span>{{ overview.institution }} · {{ overview.period }}</span>
      </footer>
    </template>
  </div>
</template>

<style scoped>
.loading-grid {
  display: grid;
  grid-template-columns: 1.2fr 0.8fr;
  gap: 26px;
}

/* ------------------------------ HERO ------------------------------ */

.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.32fr) minmax(340px, 0.68fr);
  gap: 54px;
  align-items: center;
  padding: 26px 0 52px;
}

.hero-copy h1 {
  margin: 20px 0 22px;
  font-size: clamp(36px, 3.6vw, 52px);
  line-height: 1.22;
  letter-spacing: 0.01em;
}

.hero-copy h1 em {
  position: relative;
  font-style: normal;
  color: var(--red);
  padding: 0 2px;
}

.hero-copy h1 em::after {
  content: '';
  position: absolute;
  right: 0;
  bottom: 4px;
  left: 0;
  height: 8px;
  background: linear-gradient(180deg, transparent 35%, rgba(166, 59, 42, 0.18) 35%);
  z-index: -1;
}

.hero-lede {
  max-width: 620px;
  font-size: 14.5px;
  line-height: 1.9;
  color: var(--text-soft);
  text-align: justify;
}

.hero-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
  margin-top: 24px;
  font-size: 12px;
  color: var(--ink-600);
}

.meta-item i {
  margin-right: 7px;
  font-style: normal;
  font-size: 10px;
  letter-spacing: 0.08em;
  color: var(--muted);
}

.meta-divider {
  width: 1px;
  height: 12px;
  background: var(--line-strong);
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 28px;
}

.hero-keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 26px;
  font-size: 10.5px;
  letter-spacing: 0.05em;
  color: var(--ink-400);
}

/* 引擎卡片 */

.engine-card {
  position: relative;
  padding: 24px 24px 18px;
  border: 1px solid rgba(207, 174, 116, 0.32);
  border-radius: 10px;
  color: rgba(243, 236, 221, 0.9);
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.04), transparent 42%),
    linear-gradient(158deg, #16324a 0%, #0e2033 58%, #0a1826 100%);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
}

.engine-card::before {
  content: '';
  position: absolute;
  inset: 8px;
  border: 1px solid rgba(207, 174, 116, 0.16);
  border-radius: 6px;
  pointer-events: none;
}

.engine-card::after {
  content: '';
  position: absolute;
  top: -60px;
  right: -40px;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  border: 1px solid rgba(207, 174, 116, 0.12);
  box-shadow:
    0 0 0 20px rgba(207, 174, 116, 0.02),
    0 0 0 46px rgba(207, 174, 116, 0.015);
}

.engine-stamp {
  position: absolute;
  top: 44px;
  right: 26px;
  display: grid;
  place-items: center;
  width: 54px;
  height: 54px;
  border: 1px solid rgba(190, 81, 64, 0.45);
  border-radius: 4px;
  font-family: var(--font-serif);
  font-size: 9px;
  line-height: 1.5;
  letter-spacing: 0.1em;
  text-align: center;
  color: rgba(226, 148, 130, 0.75);
  transform: rotate(7deg);
}

.engine-head {
  display: flex;
  align-items: center;
  gap: 9px;
  font-family: var(--font-mono);
  font-size: 8.5px;
  letter-spacing: 0.14em;
  color: rgba(207, 174, 116, 0.55);
}

.engine-dot {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: rgba(207, 174, 116, 0.5);
}

.engine-title {
  display: flex;
  align-items: baseline;
  gap: 12px;
  margin: 16px 0 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(207, 174, 116, 0.18);
}

.engine-title .serif {
  font-size: 22px;
  letter-spacing: 0.08em;
  color: #f7f2e6;
}

.engine-title small {
  font-size: 7.5px;
  letter-spacing: 0.16em;
  color: rgba(243, 236, 221, 0.35);
}

.engine-steps {
  display: flex;
  flex-direction: column;
}

.engine-steps li {
  display: flex;
  align-items: center;
  gap: 12px;
  height: 38px;
}

.engine-num {
  font-family: var(--font-serif);
  font-size: 11px;
  color: rgba(207, 174, 116, 0.68);
}

.engine-name {
  font-family: var(--font-serif);
  font-size: 13.5px;
  letter-spacing: 0.05em;
  color: rgba(250, 246, 236, 0.88);
}

.engine-line {
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, rgba(207, 174, 116, 0.24), transparent);
}

.engine-gauge {
  margin-top: 12px;
  padding-top: 15px;
  border-top: 1px dashed rgba(207, 174, 116, 0.16);
}

.gauge-head {
  display: flex;
  justify-content: space-between;
  font-size: 9px;
  letter-spacing: 0.06em;
  color: rgba(243, 236, 221, 0.45);
}

.gauge-head .serif {
  color: rgba(207, 174, 116, 0.7);
  letter-spacing: 0.12em;
}

.gauge-track {
  position: relative;
  height: 4px;
  margin: 12px 0 9px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
}

.gauge-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, rgba(207, 174, 116, 0.5), rgba(190, 81, 64, 0.8));
}

.gauge-track i {
  position: absolute;
  top: 50%;
  width: 9px;
  height: 9px;
  border: 2px solid #e8d6b4;
  border-radius: 50%;
  background: #0e2033;
  transform: translate(-50%, -50%);
}

.gauge-scale {
  display: flex;
  justify-content: space-between;
  font-size: 8px;
  letter-spacing: 0.08em;
  color: rgba(243, 236, 221, 0.28);
}

.engine-foot {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
  padding-top: 12px;
  border-top: 1px solid rgba(207, 174, 116, 0.14);
  font-size: 8.5px;
  letter-spacing: 0.06em;
  color: rgba(243, 236, 221, 0.32);
}

.engine-code {
  font-family: var(--font-mono);
  letter-spacing: 0.1em;
}

/* ------------------------------ 数据带 ------------------------------ */

.stat-band {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr)) minmax(220px, 0.9fr);
  margin-bottom: 64px;
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  background: rgba(255, 253, 248, 0.66);
  overflow: hidden;
}

.stat-cell {
  padding: 22px 24px;
  border-right: 1px solid var(--line);
}

.stat-value {
  font-family: var(--font-serif);
  font-size: 38px;
  font-weight: 600;
  line-height: 1.05;
  color: var(--ink-900);
}

.stat-value small {
  margin-left: 3px;
  font-family: var(--font-sans);
  font-size: 11px;
  color: var(--gold-deep);
}

.stat-label {
  margin-top: 8px;
  font-size: 11.5px;
  color: var(--text-soft);
}

.stat-note {
  margin-top: 2px;
  font-size: 10px;
  letter-spacing: 0.04em;
  color: var(--ink-400);
}

.stat-quote {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 6px;
  padding: 20px 24px;
  color: rgba(243, 236, 221, 0.75);
  background: linear-gradient(150deg, #183349, #0e2033);
}

.stat-quote svg {
  color: rgba(207, 174, 116, 0.7);
}

.stat-quote p {
  font-family: var(--font-serif);
  font-size: 12.5px;
  line-height: 1.7;
  color: rgba(250, 246, 236, 0.9);
}

.stat-quote span {
  font-size: 8.5px;
  letter-spacing: 0.05em;
  color: rgba(243, 236, 221, 0.35);
}

/* ------------------------------ 框架 ------------------------------ */

.section-block {
  margin-bottom: 62px;
}

.text-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding-bottom: 3px;
  border-bottom: 1px solid var(--line-strong);
  font-size: 11.5px;
  color: var(--ink-600);
  transition: all 0.2s var(--ease);
}

.text-link:hover {
  color: var(--red);
  border-color: var(--red);
}

.steps-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.step-card {
  position: relative;
  padding: 24px 22px 20px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: linear-gradient(180deg, #fffdf8, #faf6ec);
  transition:
    transform 0.25s var(--ease),
    border-color 0.25s var(--ease),
    box-shadow 0.25s var(--ease);
}

.step-card::after {
  content: '';
  position: absolute;
  top: 50%;
  right: -17px;
  width: 17px;
  height: 1px;
  background: var(--line-strong);
}

.step-card:last-child::after {
  display: none;
}

.step-card:hover {
  transform: translateY(-4px);
  border-color: var(--line-strong);
  box-shadow: var(--shadow-md);
}

.step-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.step-index {
  font-size: 30px;
  line-height: 1;
  color: var(--line-strong);
  transition: color 0.25s var(--ease);
}

.step-card:hover .step-index {
  color: var(--gold);
}

.step-tag {
  font-family: var(--font-mono);
  font-size: 7.5px;
  letter-spacing: 0.12em;
  color: var(--ink-300);
}

.step-card h3 {
  margin: 16px 0 8px;
  font-size: 17px;
}

.step-card p {
  min-height: 66px;
  font-size: 11.5px;
  line-height: 1.75;
  color: var(--muted);
}

.step-question {
  margin: 12px 0;
  padding: 9px 11px;
  border-left: 2px solid var(--gold);
  background: rgba(239, 229, 209, 0.36);
  font-size: 11px;
  color: var(--ink-700);
}

.step-output {
  padding-top: 11px;
  border-top: 1px dashed var(--line);
  font-size: 10px;
  line-height: 1.6;
  color: var(--ink-500);
}

.step-output span {
  display: block;
  font-family: var(--font-mono);
  font-size: 7.5px;
  letter-spacing: 0.12em;
  color: var(--ink-300);
}

/* ------------------------------ 三层 ------------------------------ */

.layer-list {
  display: flex;
  flex-direction: column;
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  background: var(--card);
  overflow: hidden;
}

.layer-row + .layer-row {
  border-top: 1px solid var(--line);
}

.layer-summary {
  display: grid;
  grid-template-columns: 54px minmax(0, 1fr) 170px 30px;
  gap: 20px;
  align-items: center;
  padding: 22px 26px;
  cursor: pointer;
  transition: background 0.2s var(--ease);
}

.layer-summary:hover {
  background: rgba(239, 229, 209, 0.24);
}

.layer-index {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  font-size: 16px;
  color: var(--gold-deep);
}

.layer-title h3 {
  font-size: 19px;
}

.layer-name-row {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.layer-sub {
  font-size: 10px;
  letter-spacing: 0.08em;
  color: var(--gold-deep);
}

.layer-title p {
  margin-top: 5px;
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--muted);
}

.layer-meter {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.meter-head {
  display: flex;
  justify-content: space-between;
  font-size: 9.5px;
  color: var(--ink-500);
}

.mono {
  font-family: var(--font-mono);
  font-size: 9.5px;
}

.layer-toggle {
  display: grid;
  place-items: center;
  color: var(--ink-300);
  transition: transform 0.25s var(--ease);
}

.layer-toggle.is-open {
  transform: rotate(90deg);
  color: var(--red);
}

.layer-detail {
  padding: 0 26px 26px;
  animation: fade-up 0.35s var(--ease) both;
}

.layer-principle {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  padding: 10px 14px;
  border: 1px dashed rgba(176, 141, 87, 0.4);
  border-radius: var(--radius-sm);
  font-size: 11px;
  color: var(--gold-deep);
  background: rgba(239, 229, 209, 0.28);
}

.duty-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.duty-card {
  padding: 16px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: var(--paper-raised);
}

.duty-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}

.duty-code {
  font-family: var(--font-serif);
  font-size: 10.5px;
  color: var(--ink-500);
}

.duty-nature {
  padding: 2px 7px;
  border-radius: 3px;
  font-size: 8.5px;
  letter-spacing: 0.04em;
  color: var(--ink-500);
  background: var(--paper-deep);
}

.duty-nature.protective {
  color: var(--jade);
  background: var(--jade-soft);
}

.duty-nature.managerial {
  color: var(--amber);
  background: var(--amber-soft);
}

.duty-nature.aggravating {
  color: var(--red);
  background: var(--red-soft);
}

.duty-nature.framework {
  color: var(--ink-500);
  background: var(--paper-deep);
}

.duty-card strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-900);
}

.duty-card p {
  margin: 6px 0 14px;
  font-size: 10.5px;
  line-height: 1.7;
  color: var(--muted);
}

.duty-conv {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) 24px;
  align-items: center;
  gap: 8px;
  font-size: 9px;
  color: var(--ink-400);
}

/* ------------------------------ 研究路线 ------------------------------ */

.research-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr);
  gap: 22px;
}

.roadmap {
  padding: 28px;
}

.roadmap-head h3 {
  margin-top: 7px;
  font-size: 20px;
}

.roadmap-list {
  margin-top: 20px;
}

.roadmap-list li {
  position: relative;
  display: flex;
  gap: 16px;
  padding-bottom: 20px;
}

.roadmap-list li:last-child {
  padding-bottom: 0;
}

.roadmap-dot {
  position: relative;
  flex: none;
  width: 7px;
  height: 7px;
  margin-top: 7px;
  border-radius: 50%;
  background: var(--gold);
}

.roadmap-list li:not(:last-child) .roadmap-dot::after {
  content: '';
  position: absolute;
  top: 11px;
  left: 3px;
  width: 1px;
  height: calc(100% + 22px);
  background: var(--line);
}

.roadmap-meta {
  display: flex;
  gap: 10px;
  font-size: 9px;
  letter-spacing: 0.06em;
  color: var(--gold-deep);
}

.roadmap-meta span:last-child {
  color: var(--ink-300);
}

.roadmap-content strong {
  display: block;
  margin: 2px 0 3px;
  font-family: var(--font-serif);
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink-900);
}

.roadmap-content p {
  font-size: 10.5px;
  line-height: 1.65;
  color: var(--muted);
}

.side-stack {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.quick-grid {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.quick-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 16px 18px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
  transition: all 0.22s var(--ease);
}

.quick-card:hover {
  transform: translateX(3px);
  border-color: var(--gold);
  box-shadow: var(--shadow-sm);
}

.quick-icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 38px;
  height: 38px;
  border: 1px solid var(--line);
  border-radius: 50%;
  color: var(--gold-deep);
  background: var(--paper-raised);
}

.quick-card strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 13.5px;
  color: var(--ink-900);
}

.quick-card p {
  margin-top: 2px;
  font-size: 10px;
  color: var(--muted);
}

.quick-arrow {
  margin-left: auto;
  color: var(--ink-300);
  transition: color 0.2s var(--ease);
}

.quick-card:hover .quick-arrow {
  color: var(--red);
}

.outcome-card {
  padding: 20px 22px;
  border: 1px solid rgba(207, 174, 116, 0.3);
  border-radius: var(--radius);
  background: linear-gradient(160deg, rgba(239, 229, 209, 0.55), rgba(250, 247, 239, 0.8));
}

.outcome-card ul {
  display: grid;
  gap: 7px;
  margin-top: 12px;
}

.outcome-card li {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 11px;
  color: var(--ink-600);
}

.outcome-card svg {
  color: var(--jade);
}

.overview-foot {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  margin-top: 54px;
  padding-top: 18px;
  border-top: 1px solid var(--line);
  font-size: 9.5px;
  line-height: 1.7;
  color: var(--ink-400);
}

.overview-foot p {
  max-width: 640px;
}

.overview-foot span {
  flex: none;
  text-align: right;
}

/* ------------------------------ 响应式 ------------------------------ */

@media (max-width: 1180px) {
  .hero {
    grid-template-columns: 1fr;
    gap: 34px;
    padding-top: 10px;
  }

  .engine-card {
    max-width: 560px;
  }

  .stat-band {
    grid-template-columns: repeat(2, 1fr);
  }

  .stat-quote {
    grid-column: span 2;
  }

  .steps-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .step-card::after {
    display: none;
  }
}

@media (max-width: 900px) {
  .layer-summary {
    grid-template-columns: 44px minmax(0, 1fr) 26px;
    gap: 14px;
  }

  .layer-meter {
    display: none;
  }

  .duty-grid {
    grid-template-columns: 1fr;
  }

  .research-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .hero-copy h1 {
    font-size: 32px;
  }

  .stat-band {
    grid-template-columns: 1fr 1fr;
  }

  .stat-cell {
    padding: 17px;
  }

  .stat-value {
    font-size: 30px;
  }

  .stat-quote {
    grid-column: span 2;
  }

  .steps-grid {
    grid-template-columns: 1fr;
  }

  .overview-foot {
    flex-direction: column;
  }

  .overview-foot span {
    text-align: left;
  }
}
</style>
