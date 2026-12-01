import { apiClient } from './client'
import type { ScheduleDay, ScheduleWeek } from '@/types/api'

export async function fetchScheduleDay(
  date: string,
  doctorId?: number,
): Promise<ScheduleDay> {
  const { data } = await apiClient.get<ScheduleDay>('/schedule/day', {
    params: { date, doctor_id: doctorId },
  })
  return data
}

export async function fetchScheduleWeek(
  date: string,
  doctorId?: number,
): Promise<ScheduleWeek> {
  const { data } = await apiClient.get<ScheduleWeek>('/schedule/week', {
    params: { date, doctor_id: doctorId },
  })
  return data
}