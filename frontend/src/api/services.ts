import { apiClient } from './client'
import type { Service, ServiceCreate, ServiceUpdate } from '@/types/api'

export async function fetchServices(search?: string): Promise<Service[]> {
  const { data } = await apiClient.get<Service[]>('/services/', {
    params: search ? { search } : undefined,
  })
  return data
}

export async function fetchService(id: number): Promise<Service> {
  const { data } = await apiClient.get<Service>(`/services/${id}`)
  return data
}

export async function createService(payload: ServiceCreate): Promise<Service> {
  const { data } = await apiClient.post<Service>('/services/', payload)
  return data
}

export async function updateService(
  id: number,
  payload: ServiceUpdate,
): Promise<Service> {
  const { data } = await apiClient.patch<Service>(`/services/${id}`, payload)
  return data
}

export async function deleteService(id: number): Promise<void> {
  await apiClient.delete(`/services/${id}`)
}