import { apiClient } from './client'
import type {
  Appointment,
  Doctor,
  DoctorCreate,
  DoctorPosition,
  DoctorUpdate,
} from '@/types/api'

export async function fetchDoctors(params?: {
  search?: string
  position?: DoctorPosition
}): Promise<Doctor[]> {
  const { data } = await apiClient.get<Doctor[]>('/doctors/', { params })
  return data
}

export async function fetchDoctor(id: number): Promise<Doctor> {
  const { data } = await apiClient.get<Doctor>(`/doctors/${id}`)
  return data
}

export async function createDoctor(payload: DoctorCreate): Promise<Doctor> {
  const { data } = await apiClient.post<Doctor>('/doctors/', payload)
  return data
}

export async function updateDoctor(
  id: number,
  payload: DoctorUpdate,
): Promise<Doctor> {
  const { data } = await apiClient.patch<Doctor>(`/doctors/${id}`, payload)
  return data
}

export async function deleteDoctor(id: number): Promise<void> {
  await apiClient.delete(`/doctors/${id}`)
}

export async function fetchDoctorAppointments(
  doctorId: number,
): Promise<Appointment[]> {
  const { data } = await apiClient.get<Appointment[]>(
    `/doctors/${doctorId}/appointments`,
  )
  return data
}