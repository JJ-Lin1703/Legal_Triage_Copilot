import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: (_to, _from, saved) => saved ?? { top: 0 },
  routes: [
    {
      path: '/',
      name: 'overview',
      component: () => import('@/views/OverviewView.vue'),
      meta: { title: '项目总览', subtitle: '研究设计与工具入口', index: '壹' },
    },
    {
      path: '/triage',
      name: 'triage',
      component: () => import('@/views/TriageView.vue'),
      meta: { title: '智能分诊', subtitle: '四步审查向导', index: '贰' },
    },
    {
      path: '/knowledge',
      name: 'knowledge',
      component: () => import('@/views/KnowledgeView.vue'),
      meta: { title: '知识库检索', subtitle: 'RAG 式规范与学理索引', index: '叁' },
    },
    {
      path: '/cases',
      name: 'cases',
      component: () => import('@/views/CasesView.vue'),
      meta: { title: '类案评释', subtitle: '首案回溯与样本检验', index: '肆' },
    },
    {
      path: '/checklist',
      name: 'checklist',
      component: () => import('@/views/ChecklistView.vue'),
      meta: { title: '要素清单', subtitle: '可逐项核验的判断工具', index: '伍' },
    },
  ],
})

router.afterEach((to) => {
  const title = to.meta.title as string | undefined
  document.title = title
    ? `${title} · Legal Triage Copilot`
    : 'Legal Triage Copilot · 法律分诊副驾驶'
})

export default router
