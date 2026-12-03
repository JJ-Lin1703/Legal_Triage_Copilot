import { request } from './client'
import type { ProjectOverview, ReviewStep, DutyLayer } from '@/types'

export function fetchOverview() {
  return request<ProjectOverview>({ url: '/project/overview', method: 'GET' })
}

export function fetchFramework() {
  return request<{ layers: DutyLayer[]; steps: ReviewStep[] }>({
    url: '/project/framework',
    method: 'GET',
  })
}
