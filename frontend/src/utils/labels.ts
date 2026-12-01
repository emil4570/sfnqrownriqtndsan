import type { AppointmentStatus, DoctorPosition } from '@/types/api'

export const appointmentStatusLabels: Record<AppointmentStatus, string> = {
  scheduled: 'Запланирован',
  completed: 'Завершён',
  cancelled: 'Отменён',
}

export const doctorPositionLabels: Record<DoctorPosition, string> = {
  therapist: 'Терапевт',
  surgeon: 'Хирург',
  orthodontist: 'Ортодонт',
  orthopedist: 'Ортопед',
  periodontist: 'Пародонтолог',
  hygienist: 'Гигиенист',
}

export const appointmentStatusTagType: Record<
  AppointmentStatus,
  'primary' | 'success' | 'info' | 'warning' | 'danger'
> = {
  scheduled: 'primary',
  completed: 'success',
  cancelled: 'info',
}

export const doctorPositions = Object.keys(
  doctorPositionLabels,
) as DoctorPosition[]

export const appointmentStatuses = Object.keys(
  appointmentStatusLabels,
) as AppointmentStatus[]