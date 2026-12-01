import { apiClient } from './client'
import type {
  Appointment,
  AppointmentCreate,
  AppointmentFilters,
  AppointmentStatusUpdate,
  AppointmentUpdate,
  AppointmentWithDetails,
} from '@/types/api'

export async function fetchAppointments(
  filters?: AppointmentFilters,
): Promise<Appointment[]> {
  const { data } = await apiClient.get<Appointment[]>('/appointments/', {
    params: filters,
  })
  return data
}

export async function fetchAppointment(
  id: number,
): Promise<AppointmentWithDetails> {
  const { data } = await apiClient.get<AppointmentWithDetails>(
    `/appointments/${id}`,
  )
  return data
}

export async function createAppointment(
  payload: AppointmentCreate,
): Promise<Appointment> {
  const { data } = await apiClient.post<Appointment>('/appointments/', payload)
  return data
}

export async function updateAppointment(
  id: number,
  payload: AppointmentUpdate,
): Promise<Appointment> {
  const { data } = await apiClient.patch<Appointment>(
    `/appointments/${id}`,
    payload,
  )
  return data
}

export async function updateAppointmentStatus(
  id: number,
  payload: AppointmentStatusUpdate,
): Promise<Appointment> {
  const { data } = await apiClient.patch<Appointment>(
    `/appointments/${id}/status`,
    payload,
  )
  return data
}