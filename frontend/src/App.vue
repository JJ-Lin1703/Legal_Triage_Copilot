<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import AppIcon from '@/components/AppIcon.vue'
import BrandSeal from '@/components/BrandSeal.vue'

const route = useRoute()
const navOpen = ref(false)

const navItems = [
  { name: 'overview', label: '项目总览', sub: 'Project', icon: 'overview', index: '壹', to: '/' },
  { name: 'triage', label: '智能分诊', sub: 'Triage', icon: 'scale', index: '贰', to: '/triage' },
  { name: 'knowledge', label: '知识库检索', sub: 'Knowledge', icon: 'book', index: '叁', to: '/knowledge' },
  { name: 'cases', label: '类案评释', sub: 'Cases', icon: 'archive', index: '肆', to: '/cases' },
  { name: 'checklist', label: '要素清单', sub: 'Checklist', icon: 'checklist', index: '伍', to: '/checklist' },
]

const pageTitle = computed(() => (route.meta.title as string) ?? '项目总览')
const pageSubtitle = computed(() => (route.meta.subtitle as string) ?? '')
const pageIndex = computed(() => (route.meta.index as string) ?? '壹')
</script>

<template>
  <div class="app-shell">
    <aside class="app-sidebar" :class="{ 'is-open': navOpen }">
      <div class="sidebar-glow"></div>
      <div class="sidebar-watermark" aria-hidden="true">法</div>

      <div class="sidebar-head">
        <RouterLink to="/" @click="navOpen = false">
          <BrandSeal />
        </RouterLink>
      </div>

      <div class="sidebar-rule">
        <span>LEGAL INTELLIGENCE SYSTEM</span>
      </div>

      <nav class="sidebar-nav" aria-label="主导航">
        <RouterLink
          v-for="item in navItems"
          :key="item.name"
          :to="item.to"
          class="nav-item"
          :class="{ 'is-active': route.name === item.name }"
          @click="navOpen = false"
        >
          <span class="nav-index">{{ item.index }}</span>
          <AppIcon :name="item.icon" :size="17" class="nav-icon" />
          <span class="nav-label">{{ item.label }}</span>
          <span class="nav-en">{{ item.sub }}</span>
        </RouterLink>
      </nav>

      <div class="sidebar-note">
        <span class="note-kicker">2027 大创 · 校级创新训练</span>
        <p>AI 幻觉致纯粹经济损失的<br />平台过错认定研究</p>
        <div class="note-meta">负责人 李昱涵 · 指导教师 朱红梅</div>
      </div>

      <div class="sidebar-foot">
        <span class="status-dot"></span>
        <span>知识库 · 版本 1.0</span>
        <span class="foot-version">v1.0</span>
      </div>
    </aside>

    <div v-if="navOpen" class="sidebar-overlay" @click="navOpen = false"></div>

    <div class="app-main">
      <header class="app-topbar">
        <button class="menu-btn" type="button" aria-label="切换导航" @click="navOpen = !navOpen">
          <AppIcon :name="navOpen ? 'close' : 'menu'" :size="19" />
        </button>

        <div class="crumb">
          <span class="crumb-index">{{ pageIndex }}</span>
          <span class="crumb-root">Legal Triage Copilot</span>
          <span class="crumb-sep">/</span>
          <span class="crumb-current">{{ pageTitle }}</span>
          <span class="crumb-sub">{{ pageSubtitle }}</span>
        </div>

        <div class="topbar-right">
          <a class="docs-link" href="http://127.0.0.1:8000/docs" target="_blank" rel="noreferrer">
            <AppIcon name="external" :size="13" />
            API 文档
          </a>
          <span class="topbar-chip">
            <span class="pulse"></span>
            知识库已就绪 · v1.0
          </span>
        </div>
      </header>

      <main class="app-content">
        <RouterView v-slot="{ Component }">
          <Transition name="page" mode="out-in">
            <component :is="Component" />
          </Transition>
        </RouterView>
      </main>
    </div>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
}

/* ---------------- 侧边栏 ---------------- */

.app-sidebar {
  position: fixed;
  z-index: 40;
  inset: 0 auto 0 0;
  display: flex;
  flex-direction: column;
  width: var(--sidebar-w);
  padding: 26px 22px 22px;
  overflow: hidden;
  color: rgba(243, 236, 221, 0.78);
  background:
    radial-gradient(420px 280px at 20% 0%, rgba(176, 141, 87, 0.16), transparent 62%),
    linear-gradient(178deg, #102537 0%, #0c1d2c 52%, #091723 100%);
  border-right: 1px solid rgba(176, 141, 87, 0.22);
}

.app-sidebar::after {
  content: '';
  position: absolute;
  inset: 0 0 0 auto;
  width: 1px;
  background: linear-gradient(180deg, transparent, rgba(207, 174, 116, 0.5) 18%, rgba(207, 174, 116, 0.15) 70%, transparent);
}

.sidebar-glow {
  position: absolute;
  top: -120px;
  right: -110px;
  width: 260px;
  height: 260px;
  border-radius: 50%;
  border: 1px solid rgba(207, 174, 116, 0.14);
  box-shadow:
    0 0 0 28px rgba(207, 174, 116, 0.03),
    0 0 0 62px rgba(207, 174, 116, 0.02);
  pointer-events: none;
}

.sidebar-watermark {
  position: absolute;
  right: -18px;
  bottom: 118px;
  font-family: var(--font-serif);
  font-size: 180px;
  line-height: 1;
  color: rgba(243, 236, 221, 0.028);
  pointer-events: none;
  user-select: none;
}

.sidebar-head {
  position: relative;
  z-index: 1;
  padding: 2px 2px 0;
}

.sidebar-rule {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 24px 2px 18px;
  font-size: 8px;
  letter-spacing: 0.16em;
  color: rgba(243, 236, 221, 0.32);
}

.sidebar-rule::before,
.sidebar-rule::after {
  content: '';
  height: 1px;
  flex: 1;
  background: rgba(243, 236, 221, 0.12);
}

.sidebar-nav {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  height: 46px;
  padding: 0 10px;
  border: 1px solid transparent;
  border-radius: 6px;
  color: rgba(243, 236, 221, 0.66);
  transition:
    background 0.22s var(--ease),
    color 0.22s var(--ease),
    border-color 0.22s var(--ease);
}

.nav-item::before {
  content: '';
  position: absolute;
  top: 50%;
  left: -22px;
  width: 2px;
  height: 0;
  transform: translateY(-50%);
  background: var(--gold);
  transition: height 0.22s var(--ease);
}

.nav-item:hover {
  color: rgba(250, 246, 236, 0.92);
  background: rgba(255, 255, 255, 0.035);
}

.nav-item.is-active {
  color: #faf5e9;
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(207, 174, 116, 0.18);
}

.nav-item.is-active::before {
  height: 22px;
}

.nav-index {
  width: 14px;
  font-family: var(--font-serif);
  font-size: 11px;
  color: rgba(207, 174, 116, 0.62);
}

.nav-item.is-active .nav-index {
  color: var(--gold);
}

.nav-icon {
  opacity: 0.82;
}

.nav-label {
  font-size: 13px;
  letter-spacing: 0.03em;
}

.nav-en {
  margin-left: auto;
  font-size: 8px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: rgba(243, 236, 221, 0.24);
  transition: color 0.2s var(--ease);
}

.nav-item.is-active .nav-en {
  color: rgba(207, 174, 116, 0.65);
}

.sidebar-note {
  position: relative;
  z-index: 1;
  margin-top: auto;
  padding: 16px 15px;
  border: 1px solid rgba(207, 174, 116, 0.22);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.028);
}

.sidebar-note::before,
.sidebar-note::after {
  content: '';
  position: absolute;
  width: 8px;
  height: 8px;
  border-color: rgba(207, 174, 116, 0.45);
  border-style: solid;
}

.sidebar-note::before {
  top: -1px;
  left: -1px;
  border-width: 1px 0 0 1px;
}

.sidebar-note::after {
  right: -1px;
  bottom: -1px;
  border-width: 0 1px 1px 0;
}

.note-kicker {
  font-size: 9px;
  letter-spacing: 0.1em;
  color: rgba(207, 174, 116, 0.82);
}

.sidebar-note p {
  margin: 8px 0 10px;
  font-family: var(--font-serif);
  font-size: 13px;
  line-height: 1.6;
  color: rgba(250, 246, 236, 0.9);
}

.note-meta {
  font-size: 9.5px;
  color: rgba(243, 236, 221, 0.38);
}

.sidebar-foot {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 16px;
  padding: 0 3px;
  font-size: 9px;
  letter-spacing: 0.06em;
  color: rgba(243, 236, 221, 0.34);
}

.status-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #6fa88b;
  box-shadow: 0 0 0 3px rgba(111, 168, 139, 0.12);
}

.foot-version {
  margin-left: auto;
  font-family: var(--font-mono);
}

/* ---------------- 主区域 ---------------- */

.app-main {
  min-height: 100vh;
  margin-left: var(--sidebar-w);
}

.app-topbar {
  position: sticky;
  z-index: 30;
  top: 0;
  display: flex;
  align-items: center;
  gap: 18px;
  height: var(--topbar-h);
  padding: 0 44px;
  border-bottom: 1px solid rgba(207, 193, 169, 0.55);
  background: rgba(244, 239, 228, 0.86);
  backdrop-filter: blur(14px);
}

.menu-btn {
  display: none;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: 1px solid var(--line);
  border-radius: 6px;
  color: var(--ink-700);
  background: var(--paper-raised);
}

.crumb {
  display: flex;
  align-items: baseline;
  gap: 9px;
  min-width: 0;
}

.crumb-index {
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border: 1px solid var(--line-strong);
  border-radius: 4px;
  font-family: var(--font-serif);
  font-size: 10px;
  color: var(--gold-deep);
  background: rgba(255, 253, 248, 0.7);
}

.crumb-root {
  font-size: 11px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
}

.crumb-sep {
  color: var(--line-strong);
}

.crumb-current {
  font-family: var(--font-serif);
  font-size: 15px;
  font-weight: 600;
  color: var(--ink-900);
}

.crumb-sub {
  padding-left: 9px;
  border-left: 1px solid var(--line);
  font-size: 11px;
  color: var(--muted);
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 18px;
  margin-left: auto;
}

.docs-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  color: var(--ink-500);
  transition: color 0.2s var(--ease);
}

.docs-link:hover {
  color: var(--red);
}

.topbar-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  height: 26px;
  padding: 0 11px;
  border: 1px solid rgba(62, 107, 89, 0.24);
  border-radius: 999px;
  font-size: 9.5px;
  letter-spacing: 0.1em;
  color: var(--jade);
  background: rgba(228, 236, 231, 0.7);
}

.pulse {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--jade);
  animation: pulse 2.4s ease infinite;
}

@keyframes pulse {
  0%,
  100% {
    box-shadow: 0 0 0 0 rgba(62, 107, 89, 0.35);
  }
  50% {
    box-shadow: 0 0 0 4px rgba(62, 107, 89, 0);
  }
}

.app-content {
  min-height: calc(100vh - var(--topbar-h));
}

/* 页面切换 */

.page-enter-active,
.page-leave-active {
  transition:
    opacity 0.26s var(--ease),
    transform 0.26s var(--ease);
}

.page-enter-from {
  opacity: 0;
  transform: translateY(8px);
}

.page-leave-to {
  opacity: 0;
  transform: translateY(-5px);
}

/* 移动端 */

.sidebar-overlay {
  position: fixed;
  z-index: 35;
  inset: 0;
  background: rgba(10, 24, 38, 0.45);
  backdrop-filter: blur(2px);
}

@media (max-width: 1080px) {
  .app-sidebar {
    transform: translateX(-100%);
    transition: transform 0.3s var(--ease);
  }

  .app-sidebar.is-open {
    transform: none;
    box-shadow: 0 0 80px rgba(0, 0, 0, 0.45);
  }

  .app-main {
    margin-left: 0;
  }

  .app-topbar {
    padding: 0 22px;
  }

  .menu-btn {
    display: inline-flex;
  }

  .crumb-sub {
    display: none;
  }
}

@media (max-width: 640px) {
  .app-topbar {
    gap: 12px;
    padding: 0 16px;
  }

  .crumb-root,
  .crumb-sep {
    display: none;
  }

  .docs-link,
  .crumb-index {
    display: none;
  }

  .topbar-chip {
    font-size: 8.5px;
  }
}
</style>
