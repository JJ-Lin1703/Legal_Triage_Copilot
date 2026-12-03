import axios from 'axios'
import type { ApiResponse } from '@/types'

const client = axios.create({
  baseURL: '/api',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail = error?.response?.data?.detail
    const message =
      typeof detail === 'string'
        ? detail
        : Array.isArray(detail)
          ? detail.map((item: { msg?: string }) => item.msg).join('；')
          : '服务暂时不可用，请确认后端已启动。'
    return Promise.reject(new Error(message))
  },
)

export async function request<T>(config: Parameters<typeof client.request>[0]): Promise<T> {
  const response = await client.request<ApiResponse<T>>(config)
  return response.data.data
}

export default client
