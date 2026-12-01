import { apiClient } from './client'
import type { Dashboard } from '@/types/api'

export async function fetchDashboard(): Promise<Dashboard> {
  const { data } = await apiClient.get<Dashboard>('/dashboard')
  return data
}