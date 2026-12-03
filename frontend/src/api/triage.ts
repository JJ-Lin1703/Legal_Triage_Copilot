import { request } from './client'
import type { TriageOptions, TriageReport, TriageRequest } from '@/types'

export function fetchTriageOptions() {
  return request<TriageOptions>({ url: '/triage/options', method: 'GET' })
}

export function fetchTriageSample() {
  return request<TriageRequest>({ url: '/triage/sample', method: 'GET' })
}

export function analyzeCase(payload: TriageRequest) {
  return request<TriageReport>({ url: '/triage/analyze', method: 'POST', data: payload })
}
