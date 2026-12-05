<script setup lang="ts">
import { onMounted, ref } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import { fetchCases } from '@/api/cases'
import type { CaseList, CaseSample } from '@/types'

const data = ref<CaseList | null>(null)
const loading = ref(true)
const error = ref('')

function dimensionRows(sample: CaseSample) {
  return Object.entries(sample.dimensions)
}

const toneClass: Record<string, string> = {
  fault: 'tone-fault',
  doubt: 'tone-doubt',
  clear: 'tone-clear',
}

onMounted(async () => {
  try {
    data.value = await fetchCases()
  } catch (cause) {
    error.value = (cause as Error).message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="page cases-page">
    <header class="page-head">
      <div>
        <span class="eyebrow">CASE COMMENTARY / 回溯检验</span>
        <h1>类案评释</h1>
        <p>
          以杭州互联网法院首例 AI 幻觉侵权案为核心文本，解析其论证结构与未完成之处，
          并以类案样本回溯检验四步框架的解释力。
        </p>
      </div>
      <span v-if="data" class="chip chip-gold">{{ 1 + data.samples.length }} 个案例样本</span>
    </header>

    <div v-if="loading" class="skeleton" style="height: 420px"></div>

    <div v-else-if="error" class="empty panel">
      <strong>案例数据载入失败</strong>
      {{ error }}
    </div>

    <template v-else-if="data">
      <!-- 首案 -->
      <section class="featured">
        <div class="featured-watermark" aria-hidden="true">判</div>
        <div class="featured-head">
          <span class="featured-badge">{{ data.featured.badge }}</span>
          <div class="featured-meta">
            <span>{{ data.featured.court }}</span>
            <i></i>
            <span>{{ data.featured.date }}</span>
            <i></i>
            <span>{{ data.featured.cause }}</span>
          </div>
        </div>
        <h2>{{ data.featured.title }}</h2>
        <p class="featured-gist">{{ data.featured.gist }}</p>
        <div class="featured-holding">
          <span class="holding-label">裁判要旨</span>
          <p>{{ data.featured.holding }}</p>
        </div>
        <div class="featured-quotes">
          <blockquote v-for="quote in data.featured.quotes" :key="quote.text">
            <AppIcon name="quote" :size="15" />
            <p>{{ quote.text }}</p>
            <cite>{{ quote.note }}</cite>
          </blockquote>
        </div>
      </section>

      <div class="case-layout">
        <section class="case-sections">
          <div class="section-head">
            <div>
              <span class="section-num">READING / 说理拆解</span>
              <h2>从裁判说理到教义学空间</h2>
            </div>
          </div>

          <article v-for="section in data.featured.sections" :key="section.id" class="case-section">
            <div class="case-section-index">{{ section.index }}</div>
            <div>
              <h3>{{ section.title }}</h3>
              <p>{{ section.content }}</p>
            </div>
          </article>

          <div class="gap-panel">
            <header>
              <span class="section-num">GAP / 未竟之处</span>
              <h3>判决留下三层判断缺口</h3>
            </header>
            <ul>
              <li v-for="item in data.featured.three_layers" :key="item.layer">
                <span class="gap-layer">{{ item.layer }}</span>
                <p>{{ item.content }}</p>
                <AppIcon name="arrow-right" :size="14" />
              </li>
            </ul>
            <RouterLink to="/triage" class="btn btn-primary btn-sm gap-cta">
              用四步框架回溯本案
              <AppIcon name="arrow-right" :size="14" />
            </RouterLink>
          </div>
        </section>

        <aside class="case-aside">
          <div class="aside-panel">
            <span class="aside-kicker">CASE SNAPSHOT</span>
            <h3>案件信息</h3>
            <dl class="case-meta-list">
              <div><dt>审理法院</dt><dd>{{ data.featured.court }}</dd></div>
              <div><dt>审结时间</dt><dd>{{ data.featured.date }}</dd></div>
              <div><dt>案由</dt><dd>{{ data.featured.cause }}</dd></div>
              <div><dt>归责路径</dt><dd>《民法典》第 1165 条第 1 款</dd></div>
            </dl>
          </div>

          <div class="aside-panel">
            <span class="aside-kicker">KEY CHECKPOINTS</span>
            <h3>首案审查要点</h3>
            <ul class="checkpoint-list">
              <li v-for="(item, index) in data.featured.checklist" :key="item">
                <span>{{ String(index + 1).padStart(2, '0') }}</span>
                <p>{{ item }}</p>
              </li>
            </ul>
          </div>

          <div class="aside-cta">
            <AppIcon name="scale" :size="20" />
            <p>将本案事实代入审查向导，观察四步框架如何生成可核验结论。</p>
            <RouterLink to="/triage" class="btn btn-secondary btn-sm">进入智能分诊</RouterLink>
          </div>
        </aside>
      </div>

      <!-- 类案样本 -->
      <section class="samples">
        <div class="section-head">
          <div>
            <span class="section-num">SAMPLE SET / 回溯检验</span>
            <h2>类案样本</h2>
            <p>以下样本为依据首案要素构造的回溯检验样本，用于检验框架在不同要素组合下的识别力，不作实证统计之用。</p>
          </div>
        </div>

        <div class="sample-grid">
          <article v-for="sample in data.samples" :key="sample.id" class="sample-card">
            <div class="sample-top">
              <span class="sample-badge">{{ sample.badge }}</span>
              <span class="result-chip" :class="toneClass[sample.tone]">{{ sample.result }}</span>
            </div>
            <h3>{{ sample.title }}</h3>
            <div class="sample-meta">{{ sample.court }} · {{ sample.date }}</div>
            <p class="sample-summary">{{ sample.summary }}</p>
            <dl class="sample-dims">
              <div v-for="[key, value] in dimensionRows(sample)" :key="key">
                <dt>{{ key }}</dt>
                <dd>{{ value }}</dd>
              </div>
            </dl>
            <div class="sample-tags">
              <span v-for="tag in sample.tags" :key="tag">{{ tag }}</span>
            </div>
          </article>
        </div>
      </section>
    </template>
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

/* 首案 */

.featured {
  position: relative;
  padding: 36px 40px;
  border-radius: var(--radius-lg);
  color: rgba(243, 236, 221, 0.78);
  background:
    radial-gradient(620px 320px at 92% -10%, rgba(176, 141, 87, 0.25), transparent 65%),
    linear-gradient(148deg, #183349 0%, #0e2033 58%, #0a1826 100%);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
}

.featured::after {
  content: '';
  position: absolute;
  inset: 10px;
  border: 1px solid rgba(207, 174, 116, 0.14);
  border-radius: 8px;
  pointer-events: none;
}

.featured-watermark {
  position: absolute;
  right: 26px;
  bottom: -50px;
  font-family: var(--font-serif);
  font-size: 220px;
  line-height: 1;
  color: rgba(243, 236, 221, 0.028);
  pointer-events: none;
}

.featured-head {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.featured-badge {
  display: inline-flex;
  align-items: center;
  height: 24px;
  padding: 0 11px;
  border: 1px solid rgba(190, 81, 64, 0.55);
  border-radius: 3px;
  font-size: 9px;
  letter-spacing: 0.1em;
  color: #e0a596;
  background: rgba(166, 59, 42, 0.16);
}

.featured-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 9px;
  letter-spacing: 0.04em;
  color: rgba(243, 236, 221, 0.4);
}

.featured-meta i {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: rgba(243, 236, 221, 0.25);
}

.featured h2 {
  position: relative;
  z-index: 1;
  max-width: 780px;
  margin: 18px 0 12px;
  font-size: clamp(26px, 2.6vw, 36px);
  color: #f7f2e6;
  letter-spacing: 0.02em;
}

.featured-gist {
  position: relative;
  z-index: 1;
  max-width: 820px;
  font-size: 12.5px;
  line-height: 1.9;
  color: rgba(243, 236, 221, 0.58);
}

.featured-holding {
  position: relative;
  z-index: 1;
  max-width: 900px;
  margin-top: 22px;
  padding: 14px 18px;
  border-left: 2px solid var(--gold);
  background: rgba(255, 255, 255, 0.045);
}

.holding-label {
  font-family: var(--font-serif);
  font-size: 10px;
  letter-spacing: 0.1em;
  color: rgba(207, 174, 116, 0.75);
}

.featured-holding p {
  margin-top: 4px;
  font-family: var(--font-serif);
  font-size: 13.5px;
  line-height: 1.8;
  color: rgba(250, 246, 236, 0.88);
}

.featured-quotes {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
  margin-top: 26px;
}

.featured-quotes blockquote {
  padding: 15px 18px;
  border: 1px solid rgba(207, 174, 116, 0.18);
  border-radius: var(--radius-sm);
  background: rgba(255, 255, 255, 0.03);
}

.featured-quotes svg {
  color: rgba(207, 174, 116, 0.55);
}

.featured-quotes p {
  margin: 7px 0 5px;
  font-family: var(--font-serif);
  font-size: 12px;
  line-height: 1.75;
  color: rgba(250, 246, 236, 0.82);
}

.featured-quotes cite {
  font-style: normal;
  font-size: 8.5px;
  letter-spacing: 0.04em;
  color: rgba(243, 236, 221, 0.32);
}

/* 说理 */

.case-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
  gap: 36px;
  margin-top: 44px;
}

.case-section {
  display: grid;
  grid-template-columns: 64px minmax(0, 1fr);
  gap: 18px;
  padding: 22px 0;
  border-bottom: 1px solid var(--line);
}

.case-section-index {
  font-family: var(--font-serif);
  font-size: 26px;
  line-height: 1.2;
  color: var(--line-strong);
}

.case-section h3 {
  margin-bottom: 7px;
  font-size: 18px;
}

.case-section p {
  font-size: 12px;
  line-height: 1.95;
  color: var(--text-soft);
  text-align: justify;
}

.gap-panel {
  margin-top: 28px;
  padding: 24px 26px;
  border: 1px solid rgba(176, 141, 87, 0.35);
  border-radius: var(--radius);
  background:
    radial-gradient(400px 220px at 100% 0%, rgba(176, 141, 87, 0.1), transparent 65%),
    var(--paper-raised);
}

.gap-panel h3 {
  margin: 5px 0 16px;
  font-size: 18px;
}

.gap-panel ul {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.gap-panel li {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 4px;
  background: rgba(255, 253, 248, 0.72);
}

.gap-layer {
  flex: none;
  padding: 1px 8px;
  border: 1px solid var(--line);
  border-radius: 3px;
  font-family: var(--font-serif);
  font-size: 9px;
  color: var(--gold-deep);
}

.gap-panel li p {
  flex: 1;
  font-size: 10.5px;
  line-height: 1.7;
  color: var(--text-soft);
}

.gap-panel li svg {
  flex: none;
  margin-top: 4px;
  color: var(--red);
}

.gap-cta {
  margin-top: 18px;
}

/* 侧栏 */

.case-aside {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.aside-panel {
  padding: 20px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
}

.aside-kicker {
  font-family: var(--font-mono);
  font-size: 7.5px;
  letter-spacing: 0.14em;
  color: var(--gold-deep);
}

.aside-panel h3 {
  margin: 5px 0 14px;
  font-size: 16px;
}

.case-meta-list {
  display: flex;
  flex-direction: column;
  gap: 9px;
  margin: 0;
}

.case-meta-list div {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding-bottom: 8px;
  border-bottom: 1px dashed var(--line);
}

.case-meta-list div:last-child {
  padding-bottom: 0;
  border-bottom: none;
}

.case-meta-list dt {
  font-size: 9.5px;
  color: var(--muted);
}

.case-meta-list dd {
  margin: 0;
  text-align: right;
  font-size: 9.5px;
  color: var(--ink-700);
}

.checkpoint-list {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.checkpoint-list li {
  display: flex;
  gap: 9px;
}

.checkpoint-list span {
  flex: none;
  font-family: var(--font-mono);
  font-size: 8px;
  color: var(--gold-deep);
}

.checkpoint-list p {
  font-size: 10px;
  line-height: 1.65;
  color: var(--text-soft);
}

.aside-cta {
  padding: 20px;
  border: 1px solid rgba(207, 174, 116, 0.3);
  border-radius: var(--radius);
  color: var(--gold-deep);
  background: linear-gradient(160deg, rgba(239, 229, 209, 0.5), rgba(250, 247, 239, 0.8));
}

.aside-cta p {
  margin: 9px 0 13px;
  font-family: var(--font-serif);
  font-size: 11.5px;
  line-height: 1.75;
  color: var(--ink-800);
}

/* 样本 */

.samples {
  margin-top: 56px;
}

.sample-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.sample-card {
  display: flex;
  flex-direction: column;
  padding: 22px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
  transition:
    transform 0.22s var(--ease),
    box-shadow 0.22s var(--ease);
}

.sample-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-md);
}

.sample-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.sample-badge {
  font-family: var(--font-mono);
  font-size: 8px;
  letter-spacing: 0.1em;
  color: var(--ink-300);
}

.result-chip {
  padding: 2px 7px;
  border-radius: 3px;
  font-size: 8px;
  white-space: nowrap;
}

.tone-fault {
  color: var(--red);
  background: var(--red-soft);
}

.tone-doubt {
  color: var(--amber);
  background: var(--amber-soft);
}

.tone-clear {
  color: var(--jade);
  background: var(--jade-soft);
}

.sample-card h3 {
  margin: 11px 0 4px;
  font-size: 16px;
  line-height: 1.5;
}

.sample-meta {
  font-size: 8.5px;
  color: var(--ink-300);
}

.sample-summary {
  margin-top: 11px;
  font-size: 10.5px;
  line-height: 1.75;
  color: var(--text-soft);
}

.sample-dims {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1px;
  margin: 14px 0;
  border: 1px solid var(--line);
  border-radius: 4px;
  background: var(--line);
  overflow: hidden;
}

.sample-dims div {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 7px 9px;
  background: var(--paper-raised);
}

.sample-dims dt {
  font-size: 8px;
  color: var(--ink-300);
}

.sample-dims dd {
  margin: 0;
  font-size: 9px;
  line-height: 1.45;
  color: var(--ink-700);
}

.sample-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: auto;
}

.sample-tags span {
  padding: 1px 7px;
  border: 1px solid var(--line);
  border-radius: 999px;
  font-size: 8px;
  color: var(--ink-400);
}

/* 响应式 */

@media (max-width: 1180px) {
  .case-layout {
    grid-template-columns: 1fr;
  }

  .case-aside {
    display: grid;
    grid-template-columns: 1fr 1fr;
  }

  .aside-cta {
    grid-column: span 2;
  }

  .sample-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 760px) {
  .page-head {
    flex-direction: column;
    align-items: flex-start;
  }

  .featured {
    padding: 26px 22px;
  }

  .featured-head {
    flex-direction: column;
    align-items: flex-start;
    gap: 9px;
  }

  .featured-quotes {
    grid-template-columns: 1fr;
  }

  .case-section {
    grid-template-columns: 40px 1fr;
    gap: 10px;
  }

  .case-aside {
    grid-template-columns: 1fr;
  }

  .aside-cta {
    grid-column: auto;
  }

  .sample-grid {
    grid-template-columns: 1fr;
  }
}
</style>
