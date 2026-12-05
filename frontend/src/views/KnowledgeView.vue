<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import { fetchKnowledgeDoc, fetchKnowledgeStats, searchKnowledge } from '@/api/knowledge'
import type { KnowledgeDoc, KnowledgeStats, SearchResponse } from '@/types'

const query = ref('')
const category = ref('all')
const results = ref<SearchResponse | null>(null)
const stats = ref<KnowledgeStats | null>(null)
const loading = ref(false)
const error = ref('')
const detail = ref<KnowledgeDoc | null>(null)
const detailLoading = ref(false)

const categories = computed(() => stats.value?.categories ?? [{ id: 'all', name: '全部文献' }])

const pipeline = [
  { index: '01', name: '查询解析', desc: '中文二元分词 + 关键词抽取' },
  { index: '02', name: '字段加权召回', desc: '标题 / 标签 / 摘要 / 正文' },
  { index: '03', name: '重合度重排', desc: '词元重合 + 类别先验' },
  { index: '04', name: '引用片段生成', desc: '命中高亮 + 来源回溯' },
]

async function runSearch(value?: string) {
  if (value !== undefined) query.value = value
  loading.value = true
  error.value = ''
  try {
    results.value = await searchKnowledge(query.value, category.value, 8)
  } catch (cause) {
    error.value = (cause as Error).message
  } finally {
    loading.value = false
  }
}

function selectCategory(id: string) {
  category.value = id
  runSearch()
}

async function openDetail(id: string) {
  detailLoading.value = true
  try {
    detail.value = await fetchKnowledgeDoc(id)
  } catch (cause) {
    error.value = (cause as Error).message
  } finally {
    detailLoading.value = false
  }
}

function closeDetail() {
  detail.value = null
}

onMounted(async () => {
  try {
    stats.value = await fetchKnowledgeStats()
  } catch (cause) {
    error.value = (cause as Error).message
  }
  await runSearch()
})
</script>

<template>
  <div class="page knowledge-page">
    <header class="page-head">
      <div>
        <span class="eyebrow">KNOWLEDGE RETRIEVAL / RAG 视角</span>
        <h1>知识库检索</h1>
        <p>
          以检索增强生成（RAG）的技术视角组织规范、案例与学理文献，
          为义务识别与违反判断提供可回溯的引用依据。
        </p>
      </div>
      <div class="head-stats" v-if="stats">
        <div><strong>{{ stats.total }}</strong><span>份文献</span></div>
        <div><strong>5</strong><span>大类别</span></div>
        <div><strong>{{ results?.took_ms ?? 0 }}</strong><span>ms 检索</span></div>
      </div>
    </header>

    <!-- 搜索区 -->
    <section class="search-hero">
      <div class="search-inner">
        <span class="search-kicker">LEGAL RAG · KNOWLEDGE RETRIEVAL</span>
        <div class="search-bar">
          <AppIcon name="search" :size="19" />
          <input
            v-model="query"
            type="search"
            placeholder="检索规范条文、裁判要旨或学理观点，如「纯粹经济损失 注意义务」"
            @keyup.enter="runSearch()"
          />
          <button class="search-btn" type="button" :disabled="loading" @click="runSearch()">
            {{ loading ? '检索中' : '检索' }}
          </button>
        </div>
        <div class="suggest-row">
          <span>试试</span>
          <button
            v-for="item in results?.suggested_queries ?? []"
            :key="item"
            type="button"
            class="suggest"
            @click="runSearch(item)"
          >
            {{ item }}
          </button>
        </div>
      </div>
      <div class="search-seal" aria-hidden="true">
        <span>检索</span>
        <small>RAG</small>
      </div>
    </section>

    <div v-if="error" class="alert page-alert">
      <AppIcon name="alert" :size="16" />
      {{ error }}
    </div>

    <!-- 分类 -->
    <div class="category-bar">
      <button
        v-for="item in categories"
        :key="item.id"
        type="button"
        class="category-tab"
        :class="{ 'is-active': category === item.id }"
        @click="selectCategory(item.id)"
      >
        {{ item.name }}
        <span v-if="stats?.counts[item.id]">{{ stats.counts[item.id] }}</span>
      </button>
      <span class="result-meta">
        {{ results ? `命中 ${results.total} 条 · 取前 ${results.hits.length} 条` : '正在载入…' }}
      </span>
    </div>

    <div class="knowledge-grid">
      <section class="result-list">
        <div v-if="loading" class="skeleton-list">
          <div v-for="index in 3" :key="index" class="skeleton" style="height: 148px"></div>
        </div>

        <template v-else>
          <article
            v-for="hit in results?.hits ?? []"
            :key="hit.id"
            class="result-card"
            @click="openDetail(hit.id)"
          >
            <div class="result-top">
              <div class="result-tags">
                <span class="result-cat" :class="hit.category">{{ hit.category_label }}</span>
                <span class="result-step">{{ hit.related_step }}</span>
              </div>
              <div class="result-score">
                <span>相关度</span>
                <div class="score-track"><i :style="{ width: `${hit.score}%` }"></i></div>
                <strong>{{ hit.score }}</strong>
              </div>
            </div>
            <h2>{{ hit.title }}</h2>
            <p class="result-snippet" v-html="hit.snippet"></p>
            <div class="result-foot">
              <span class="result-source">{{ hit.source }} · {{ hit.article }}</span>
              <div class="result-tag-row">
                <span v-for="tag in hit.tags.slice(0, 3)" :key="tag">{{ tag }}</span>
              </div>
              <button class="result-open" type="button">
                查看原文
                <AppIcon name="arrow-right" :size="13" />
              </button>
            </div>
          </article>

          <div v-if="!results?.hits.length" class="empty panel">
            <strong>未检索到相关文献</strong>
            尝试更换关键词，或切换至「全部文献」类别。
          </div>
        </template>
      </section>

      <aside class="knowledge-aside">
        <div class="aside-panel">
          <span class="aside-kicker">RETRIEVAL PIPELINE</span>
          <h3>检索链路</h3>
          <ol class="pipeline">
            <li v-for="item in pipeline" :key="item.index">
              <span class="pipeline-index">{{ item.index }}</span>
              <div>
                <strong>{{ item.name }}</strong>
                <p>{{ item.desc }}</p>
              </div>
            </li>
          </ol>
          <div class="aside-foot">
            <span>引擎</span>
            <code>{{ stats?.engine ?? 'field-weighted lexical index' }}</code>
          </div>
        </div>

        <div class="aside-panel">
          <span class="aside-kicker">CORPUS COMPOSITION</span>
          <h3>知识库构成</h3>
          <ul class="corpus-list">
            <li v-for="item in categories.filter((entry) => entry.id !== 'all')" :key="item.id">
              <span>{{ item.name }}</span>
              <div class="corpus-track">
                <i
                  :style="{
                    width: `${stats?.counts[item.id] ? (stats.counts[item.id] / (stats?.total || 1)) * 100 : 0}%`,
                  }"
                ></i>
              </div>
              <strong>{{ stats?.counts[item.id] ?? 0 }}</strong>
            </li>
          </ul>
        </div>

        <div class="aside-quote">
          <AppIcon name="quote" :size="17" />
          <p>RAG 的价值不在于替代判断，而在于让每一个规范援引都可回溯。</p>
          <span>项目技术观察 · 检索增强生成</span>
        </div>
      </aside>
    </div>

    <!-- 文献详情 -->
    <Teleport to="body">
      <Transition name="drawer">
        <div v-if="detail" class="detail-mask" @click.self="closeDetail">
          <article class="detail-panel">
            <button class="detail-close" type="button" aria-label="关闭" @click="closeDetail">
              <AppIcon name="close" :size="18" />
            </button>
            <span class="detail-cat">{{ detail.category_label }} · {{ detail.related_step }}</span>
            <h2>{{ detail.title }}</h2>
            <div class="detail-source">
              <span>{{ detail.source }}</span>
              <i></i>
              <span>{{ detail.article }}</span>
            </div>
            <div class="detail-tags">
              <span v-for="tag in detail.tags" :key="tag">{{ tag }}</span>
            </div>
            <div class="detail-section">
              <span class="detail-kicker">要点摘录</span>
              <p class="detail-content">{{ detail.content }}</p>
            </div>
            <div class="detail-section">
              <span class="detail-kicker">可核验要点</span>
              <ul class="detail-points">
                <li v-for="point in detail.key_points" :key="point">{{ point }}</li>
              </ul>
            </div>
            <footer class="detail-foot">
              <span>引用格式</span>
              <code>{{ detail.citation }}</code>
            </footer>
          </article>
        </div>
      </Transition>
    </Teleport>

    <div v-if="detailLoading" class="detail-loading">
      <div class="skeleton" style="height: 60vh; width: min(640px, 90vw)"></div>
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
  max-width: 680px;
  font-size: 13px;
  line-height: 1.8;
  color: var(--muted);
}

.head-stats {
  display: flex;
  gap: 26px;
  flex: none;
}

.head-stats div {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.head-stats strong {
  font-family: var(--font-serif);
  font-size: 24px;
  line-height: 1.1;
  color: var(--ink-900);
}

.head-stats span {
  font-size: 9px;
  letter-spacing: 0.06em;
  color: var(--ink-400);
}

/* 搜索区 */

.search-hero {
  position: relative;
  padding: 34px 38px;
  border-radius: var(--radius-lg);
  color: rgba(243, 236, 221, 0.8);
  background:
    radial-gradient(500px 260px at 88% -20%, rgba(176, 141, 87, 0.28), transparent 65%),
    linear-gradient(145deg, #173248 0%, #0e2033 62%, #0a1826 100%);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
}

.search-hero::after {
  content: '';
  position: absolute;
  inset: 10px;
  border: 1px solid rgba(207, 174, 116, 0.15);
  border-radius: 8px;
  pointer-events: none;
}

.search-inner {
  position: relative;
  z-index: 1;
  max-width: 900px;
}

.search-kicker {
  font-family: var(--font-mono);
  font-size: 8.5px;
  letter-spacing: 0.16em;
  color: rgba(207, 174, 116, 0.62);
}

.search-bar {
  display: flex;
  align-items: center;
  gap: 13px;
  height: 56px;
  margin: 16px 0 14px;
  padding: 0 8px 0 18px;
  border: 1px solid rgba(207, 174, 116, 0.28);
  border-radius: 7px;
  color: rgba(243, 236, 221, 0.5);
  background: rgba(255, 255, 255, 0.055);
  transition: border-color 0.2s var(--ease);
}

.search-bar:focus-within {
  border-color: rgba(207, 174, 116, 0.65);
  background: rgba(255, 255, 255, 0.075);
}

.search-bar input {
  flex: 1;
  min-width: 0;
  border: none;
  outline: none;
  font-size: 13px;
  color: #f7f2e6;
  background: transparent;
}

.search-bar input::placeholder {
  color: rgba(243, 236, 221, 0.36);
}

.search-bar input::-webkit-search-cancel-button {
  filter: invert(0.7);
}

.search-btn {
  height: 40px;
  padding: 0 22px;
  border-radius: 5px;
  font-size: 12px;
  letter-spacing: 0.08em;
  color: #f5efe2;
  background: linear-gradient(160deg, #b8482f, #923224);
  transition: filter 0.2s var(--ease);
}

.search-btn:hover {
  filter: brightness(1.08);
}

.suggest-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  font-size: 9px;
  color: rgba(243, 236, 221, 0.32);
}

.suggest {
  padding: 3px 9px;
  border: 1px solid rgba(243, 236, 221, 0.13);
  border-radius: 999px;
  font-size: 9.5px;
  color: rgba(243, 236, 221, 0.62);
  transition: all 0.2s var(--ease);
}

.suggest:hover {
  color: #f7f2e6;
  border-color: rgba(207, 174, 116, 0.5);
  background: rgba(207, 174, 116, 0.1);
}

.search-seal {
  position: absolute;
  top: 50%;
  right: 54px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 84px;
  height: 84px;
  border: 1px solid rgba(207, 174, 116, 0.25);
  border-radius: 50%;
  color: rgba(207, 174, 116, 0.5);
  transform: translateY(-50%) rotate(-8deg);
}

.search-seal span {
  font-family: var(--font-serif);
  font-size: 18px;
  letter-spacing: 0.14em;
}

.search-seal small {
  margin-top: 3px;
  font-family: var(--font-mono);
  font-size: 7px;
  letter-spacing: 0.2em;
}

.page-alert {
  margin-top: 16px;
}

/* 分类 */

.category-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 5px;
  margin: 22px 0 18px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--line);
}

.category-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 30px;
  padding: 0 13px;
  border-radius: 4px;
  font-size: 11px;
  color: var(--ink-500);
  transition: all 0.18s var(--ease);
}

.category-tab span {
  display: grid;
  place-items: center;
  min-width: 16px;
  height: 15px;
  padding: 0 4px;
  border-radius: 999px;
  font-size: 8px;
  background: rgba(23, 41, 58, 0.07);
}

.category-tab:hover {
  color: var(--ink-900);
  background: rgba(255, 253, 248, 0.7);
}

.category-tab.is-active {
  color: #f7f2e6;
  background: var(--ink-800);
}

.category-tab.is-active span {
  background: rgba(255, 255, 255, 0.16);
}

.result-meta {
  margin-left: auto;
  font-size: 9px;
  color: var(--ink-300);
}

/* 布局 */

.knowledge-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 296px;
  gap: 22px;
  align-items: start;
}

.result-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.skeleton-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-card {
  padding: 20px 22px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
  cursor: pointer;
  transition:
    transform 0.22s var(--ease),
    border-color 0.22s var(--ease),
    box-shadow 0.22s var(--ease);
}

.result-card:hover {
  transform: translateY(-2px);
  border-color: var(--line-strong);
  box-shadow: var(--shadow-md);
}

.result-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.result-tags {
  display: flex;
  align-items: center;
  gap: 7px;
}

.result-cat {
  padding: 2px 8px;
  border-radius: 3px;
  font-size: 8.5px;
  letter-spacing: 0.04em;
  color: var(--gold-deep);
  background: var(--gold-soft);
}

.result-cat.case {
  color: var(--red);
  background: var(--red-soft);
}

.result-cat.scholarship {
  color: var(--jade);
  background: var(--jade-soft);
}

.result-cat.technical {
  color: var(--ink-600);
  background: var(--paper-deep);
}

.result-step {
  font-size: 8.5px;
  color: var(--ink-300);
}

.result-score {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 8px;
  color: var(--ink-300);
}

.score-track {
  width: 54px;
  height: 3px;
  border-radius: 999px;
  background: var(--paper-deep);
}

.score-track i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--gold), var(--red));
}

.result-score strong {
  font-family: var(--font-mono);
  font-size: 9px;
  font-weight: 500;
  color: var(--gold-deep);
}

.result-card h2 {
  margin: 10px 0 6px;
  font-size: 17px;
  letter-spacing: 0.01em;
}

.result-snippet {
  font-size: 11.5px;
  line-height: 1.8;
  color: var(--text-soft);
}

.result-snippet :deep(mark) {
  padding: 0 2px;
  color: var(--red);
  background: linear-gradient(180deg, transparent 55%, rgba(166, 59, 42, 0.15) 55%);
}

.result-foot {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 13px;
  padding-top: 11px;
  border-top: 1px dashed var(--line);
}

.result-source {
  font-size: 8.5px;
  color: var(--ink-400);
}

.result-tag-row {
  display: flex;
  gap: 5px;
}

.result-tag-row span {
  padding: 1px 6px;
  border: 1px solid var(--line);
  border-radius: 999px;
  font-size: 8px;
  color: var(--ink-400);
}

.result-open {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-left: auto;
  font-size: 9.5px;
  color: var(--gold-deep);
}

/* 侧栏 */

.knowledge-aside {
  position: sticky;
  top: calc(var(--topbar-h) + 20px);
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
  letter-spacing: 0.15em;
  color: var(--gold-deep);
}

.aside-panel h3 {
  margin: 5px 0 15px;
  font-size: 16px;
}

.pipeline {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.pipeline li {
  display: flex;
  gap: 11px;
}

.pipeline-index {
  display: grid;
  place-items: center;
  flex: none;
  width: 22px;
  height: 22px;
  border: 1px solid var(--line);
  border-radius: 50%;
  font-family: var(--font-mono);
  font-size: 8px;
  color: var(--gold-deep);
}

.pipeline strong {
  display: block;
  font-size: 10.5px;
  font-weight: 600;
  color: var(--ink-800);
}

.pipeline p {
  font-size: 9px;
  color: var(--muted);
}

.aside-foot {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px dashed var(--line);
  font-size: 8px;
  color: var(--ink-300);
}

.aside-foot code {
  font-family: var(--font-mono);
  color: var(--ink-500);
}

.corpus-list {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.corpus-list li {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 9.5px;
  color: var(--ink-500);
}

.corpus-list li > span {
  width: 46px;
  flex: none;
}

.corpus-track {
  flex: 1;
  height: 4px;
  border-radius: 999px;
  background: var(--paper-deep);
  overflow: hidden;
}

.corpus-track i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--gold), var(--gold-deep));
}

.corpus-list strong {
  width: 14px;
  font-family: var(--font-mono);
  font-size: 8px;
  text-align: right;
  color: var(--ink-400);
}

.aside-quote {
  padding: 18px 20px;
  border: 1px solid rgba(207, 174, 116, 0.24);
  border-radius: var(--radius);
  color: var(--gold-deep);
  background: linear-gradient(160deg, rgba(239, 229, 209, 0.42), rgba(250, 247, 239, 0.7));
}

.aside-quote p {
  margin-top: 8px;
  font-family: var(--font-serif);
  font-size: 11.5px;
  line-height: 1.8;
  color: var(--ink-800);
}

.aside-quote span {
  display: block;
  margin-top: 8px;
  font-size: 8px;
  color: var(--ink-400);
}

/* 详情抽屉 */

.detail-mask {
  position: fixed;
  z-index: 80;
  inset: 0;
  display: flex;
  justify-content: flex-end;
  background: rgba(10, 24, 38, 0.5);
  backdrop-filter: blur(4px);
}

.detail-panel {
  position: relative;
  width: min(620px, 94vw);
  height: 100%;
  padding: 42px 44px;
  overflow-y: auto;
  background:
    radial-gradient(600px 300px at 100% 0%, rgba(176, 141, 87, 0.12), transparent 60%),
    var(--paper-raised);
  box-shadow: -30px 0 80px rgba(10, 24, 38, 0.3);
}

.detail-close {
  position: absolute;
  top: 20px;
  right: 20px;
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  border: 1px solid var(--line);
  border-radius: 50%;
  color: var(--ink-500);
  background: rgba(255, 253, 248, 0.8);
  transition: all 0.2s var(--ease);
}

.detail-close:hover {
  color: var(--red);
  border-color: var(--red);
}

.detail-cat {
  font-family: var(--font-mono);
  font-size: 8.5px;
  letter-spacing: 0.12em;
  color: var(--gold-deep);
}

.detail-panel h2 {
  margin: 10px 0 8px;
  padding-right: 30px;
  font-size: 25px;
  line-height: 1.45;
}

.detail-source {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 10px;
  color: var(--muted);
}

.detail-source i {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: var(--line-strong);
}

.detail-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 16px 0 22px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line);
}

.detail-tags span {
  padding: 2px 8px;
  border: 1px solid var(--line);
  border-radius: 999px;
  font-size: 8.5px;
  color: var(--ink-500);
}

.detail-section {
  margin-bottom: 24px;
}

.detail-kicker {
  display: inline-block;
  margin-bottom: 9px;
  font-family: var(--font-serif);
  font-size: 13px;
  color: var(--gold-deep);
}

.detail-content {
  font-size: 12.5px;
  line-height: 2;
  color: var(--text-soft);
  text-align: justify;
}

.detail-points {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-points li {
  position: relative;
  padding: 9px 12px 9px 26px;
  border-radius: 4px;
  font-size: 10.5px;
  line-height: 1.7;
  color: var(--ink-600);
  background: rgba(239, 229, 209, 0.32);
}

.detail-points li::before {
  content: '§';
  position: absolute;
  top: 8px;
  left: 11px;
  font-family: var(--font-serif);
  color: var(--gold);
}

.detail-foot {
  padding-top: 15px;
  border-top: 1px dashed var(--line);
}

.detail-foot span {
  display: block;
  font-size: 8.5px;
  color: var(--ink-300);
}

.detail-foot code {
  display: block;
  margin-top: 4px;
  font-family: var(--font-mono);
  font-size: 9.5px;
  color: var(--ink-600);
}

.detail-loading {
  position: fixed;
  z-index: 80;
  inset: 0;
  display: grid;
  place-items: center;
  background: rgba(10, 24, 38, 0.35);
}

.drawer-enter-active,
.drawer-leave-active {
  transition: opacity 0.25s var(--ease);
}

.drawer-enter-active .detail-panel,
.drawer-leave-active .detail-panel {
  transition: transform 0.3s var(--ease);
}

.drawer-enter-from,
.drawer-leave-to {
  opacity: 0;
}

.drawer-enter-from .detail-panel,
.drawer-leave-to .detail-panel {
  transform: translateX(40px);
}

/* 响应式 */

@media (max-width: 1180px) {
  .knowledge-grid {
    grid-template-columns: 1fr;
  }

  .knowledge-aside {
    position: static;
    display: grid;
    grid-template-columns: 1fr 1fr;
  }

  .aside-quote {
    grid-column: span 2;
  }

  .search-seal {
    display: none;
  }
}

@media (max-width: 760px) {
  .page-head {
    flex-direction: column;
    align-items: flex-start;
  }

  .head-stats {
    gap: 20px;
  }

  .search-hero {
    padding: 24px 20px;
  }

  .search-bar {
    height: auto;
    flex-wrap: wrap;
    padding: 12px 14px;
  }

  .search-bar input {
    width: 100%;
    flex: 1 1 100%;
    height: 32px;
  }

  .search-btn {
    width: 100%;
  }

  .knowledge-aside {
    grid-template-columns: 1fr;
  }

  .aside-quote {
    grid-column: auto;
  }

  .result-foot {
    flex-wrap: wrap;
  }

  .result-tag-row {
    display: none;
  }

  .detail-panel {
    padding: 34px 24px;
  }

  .detail-panel h2 {
    font-size: 21px;
  }
}
</style>
