import { defineStore } from 'pinia'
import { computed, reactive, ref, watch } from 'vue'
import { analyzeCase, fetchTriageOptions, fetchTriageSample } from '@/api/triage'
import type { TriageOptions, TriageReport, TriageRequest } from '@/types'

const DRAFT_KEY = 'ltc.triage.draft.v1'
const REPORT_KEY = 'ltc.triage.report.v1'

export function createDefaultDraft(): TriageRequest {
  return {
    case_name: '',
    scenario: 'education',
    loss_type: 'pure_economic',
    loss_amount: null,
    loss_description: '',
    statutory_ids: ['art4_5', 'art10'],
    contract: {
      accuracy_notice: true,
      risk_warning: false,
      liability_limit: false,
      service_commitment: false,
    },
    tech: {
      retrieval_augmented: false,
      source_citation: false,
      confidence_signal: false,
      human_review: false,
      fact_check: false,
      prominent_disclaimer: false,
      content_label: false,
      red_team: false,
    },
    reliance: {
      user_relied: true,
      verification_possible: true,
      prompted: 'none',
    },
    causation: {
      foreseeability: 'medium',
      intervening_factor: false,
    },
    notes: '',
  }
}

function readStorage<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key)
    if (!raw) return fallback
    return { ...fallback, ...JSON.parse(raw) } as T
  } catch {
    return fallback
  }
}

function readReport(): TriageReport | null {
  try {
    const raw = localStorage.getItem(REPORT_KEY)
    return raw ? (JSON.parse(raw) as TriageReport) : null
  } catch {
    return null
  }
}

export const useTriageStore = defineStore('triage', () => {
  const options = ref<TriageOptions | null>(null)
  const optionsLoading = ref(false)
  const draft = reactive<TriageRequest>(readStorage(DRAFT_KEY, createDefaultDraft()))
  const report = ref<TriageReport | null>(readReport())
  const loading = ref(false)
  const error = ref('')

  const hasReport = computed(() => Boolean(report.value))

  async function ensureOptions() {
    if (options.value || optionsLoading.value) return
    optionsLoading.value = true
    try {
      options.value = await fetchTriageOptions()
    } catch (cause) {
      error.value = (cause as Error).message
    } finally {
      optionsLoading.value = false
    }
  }

  async function loadSample() {
    error.value = ''
    try {
      const sample = await fetchTriageSample()
      Object.assign(draft, sample)
      report.value = null
      localStorage.removeItem(REPORT_KEY)
    } catch (cause) {
      error.value = (cause as Error).message
    }
  }

  async function analyze() {
    loading.value = true
    error.value = ''
    try {
      const amount = draft.loss_amount as number | string | null
      report.value = await analyzeCase({
        ...draft,
        loss_amount: amount === '' || amount === null ? null : Number(amount),
      })
      return report.value
    } catch (cause) {
      error.value = (cause as Error).message
      return null
    } finally {
      loading.value = false
    }
  }

  function clearReport() {
    report.value = null
    localStorage.removeItem(REPORT_KEY)
  }

  function resetAll() {
    Object.assign(draft, createDefaultDraft())
    clearReport()
    error.value = ''
  }

  watch(
    draft,
    (value) => {
      localStorage.setItem(DRAFT_KEY, JSON.stringify(value))
    },
    { deep: true },
  )

  watch(report, (value) => {
    if (value) {
      localStorage.setItem(REPORT_KEY, JSON.stringify(value))
    } else {
      localStorage.removeItem(REPORT_KEY)
    }
  })

  return {
    options,
    optionsLoading,
    draft,
    report,
    loading,
    error,
    hasReport,
    ensureOptions,
    loadSample,
    analyze,
    clearReport,
    resetAll,
  }
})
