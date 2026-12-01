import { apiClient } from './client'
import type {
  Appointment,
  Patient,
  PatientCreate,
  PatientUpdate,
} from '@/types/api'

export async function fetchPatients(search?: string): Promise<Patient[]> {
  const { data } = await apiClient.get<Patient[]>('/patients/', {
    params: search ? { search } : undefined,
  })
  return data
}

export async function fetchPatient(id: number): Promise<Patient> {
  const { data } = await apiClient.get<Patient>(`/patients/${id}`)
  return data
}

export async function createPatient(payload: PatientCreate): Promise<Patient> {
  const { data } = await apiClient.post<Patient>('/patients/', payload)
  return data
}

export async function updatePatient(
  id: number,
  payload: PatientUpdate,
): Promise<Patient> {
  const { data } = await apiClient.patch<Patient>(`/patients/${id}`, payload)
  return data
}

export async function deletePatient(id: number): Promise<void> {
  await apiClient.delete(`/patients/${id}`)
}

export async function fetchPatientAppointments(
  patientId: number,
): Promise<Appointment[]> {
  const { data } = await apiClient.get<Appointment[]>(
    `/patients/${patientId}/appointments`,
  )
  return data
}