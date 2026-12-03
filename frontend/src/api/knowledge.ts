import { request } from './client'
import type { KnowledgeDoc, KnowledgeStats, SearchResponse } from '@/types'

export function searchKnowledge(query: string, category = 'all', topK = 6) {
  return request<SearchResponse>({
    url: '/knowledge/search',
    method: 'POST',
    data: { query, category, top_k: topK },
  })
}

export function fetchKnowledgeStats() {
  return request<KnowledgeStats>({ url: '/knowledge/stats', method: 'GET' })
}

export function fetchKnowledgeDoc(docId: string) {
  return request<KnowledgeDoc>({ url: `/knowledge/documents/${docId}`, method: 'GET' })
}
