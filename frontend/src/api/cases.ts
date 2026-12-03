import { request } from './client'
import type { CaseList } from '@/types'

export function fetchCases() {
  return request<CaseList>({ url: '/cases', method: 'GET' })
}
