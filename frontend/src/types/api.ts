export type AppointmentStatus = 'scheduled' | 'completed' | 'cancelled'

export type DoctorPosition =
  | 'therapist'
  | 'surgeon'
  | 'orthodontist'
  | 'orthopedist'
  | 'periodontist'
  | 'hygienist'

export interface Patient {
  id: number
  full_name: string
  birth_date: string
  phone: string
  email: string | null
}

export interface PatientCreate {
  full_name: string
  birth_date: string
  phone: string
  email?: string | null
}

export interface PatientUpdate {
  full_name?: string
  birth_date?: string
  phone?: string
  email?: string | null
}

export interface Doctor {
  id: number
  full_name: string
  position: DoctorPosition
  phone: string
}

export interface DoctorCreate {
  full_name: string
  position: DoctorPosition
  phone: string
}

export interface DoctorUpdate {
  full_name?: string
  position?: DoctorPosition
  phone?: string
}

export interface Service {
  id: number
  name: string
  description: string | null
  price: string
}

export interface ServiceCreate {
  name: string
  description?: string | null
  price: number | string
}

export interface ServiceUpdate {
  name?: string
  description?: string | null
  price?: number | string
}

export interface Appointment {
  id: number
  patient_id: number
  doctor_id: number
  service_id: number
  start_time: string
  end_time: string
  status: AppointmentStatus
  complaints: string | null
  diagnosis: string | null
  recommendations: string | null
}

export interface AppointmentWithDetails extends Appointment {
  patient: Patient
  doctor: Doctor
  service: Service
}

export interface AppointmentCreate {
  patient_id: number
  doctor_id: number
  service_id: number
  start_time: string
  end_time: string
  complaints?: string | null
  diagnosis?: string | null
  recommendations?: string | null
}

export interface AppointmentUpdate {
  patient_id?: number
  doctor_id?: number
  service_id?: number
  start_time?: string
  end_time?: string
  complaints?: string | null
  diagnosis?: string | null
  recommendations?: string | null
}

export interface AppointmentStatusUpdate {
  status: AppointmentStatus
}

export interface AppointmentFilters {
  patient_id?: number
  doctor_id?: number
  service_id?: number
  status?: AppointmentStatus
  date_from?: string
  date_to?: string
}

export interface Dashboard {
  patients_count: number
  doctors_count: number
  services_count: number
  appointments_today_count: number
  scheduled_today_count: number
  completed_today_count: number
}

export interface ScheduleDay {
  date: string
  appointments: AppointmentWithDetails[]
}

export interface ScheduleWeek {
  week_start: string
  week_end: string
  appointments: AppointmentWithDetails[]
}