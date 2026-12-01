import { defineStore } from 'pinia'
import { ref } from 'vue'
import { fetchDoctors } from '@/api/doctors'
import { fetchPatients } from '@/api/patients'
import { fetchServices } from '@/api/services'
import type { Doctor, Patient, Service } from '@/types/api'
export const useReferenceStore = defineStore('reference', () => {
  const doctors = ref<Doctor[]>([])
  const patients = ref<Patient[]>([])
  const services = ref<Service[]>([])

  const doctorsLoaded = ref(false)
  const patientsLoaded = ref(false)
  const servicesLoaded = ref(false)

  const loadingDoctors = ref(false)
  const loadingPatients = ref(false)
  const loadingServices = ref(false)

  async function loadDoctors(force = false) {
    if (doctorsLoaded.value && !force) return
    loadingDoctors.value = true
    try {
      doctors.value = await fetchDoctors()
      doctorsLoaded.value = true
    } catch (e) {
      throw e
    } finally {
      loadingDoctors.value = false
    }
  }

  async function loadPatients(force = false) {
    if (patientsLoaded.value && !force) return
    loadingPatients.value = true
    try {
      patients.value = await fetchPatients()
      patientsLoaded.value = true
    } catch (e) {
      throw e
    } finally {
      loadingPatients.value = false
    }
  }

  async function loadServices(force = false) {
    if (servicesLoaded.value && !force) return
    loadingServices.value = true
    try {
      services.value = await fetchServices()
      servicesLoaded.value = true
    } catch (e) {
      throw e
    } finally {
      loadingServices.value = false
    }
  }

  async function ensureAll() {
    await Promise.all([loadDoctors(), loadPatients(), loadServices()])
  }

  function doctorName(id: number): string {
    return doctors.value.find((d) => d.id === id)?.full_name ?? `Врач #${id}`
  }

  function patientName(id: number): string {
    return patients.value.find((p) => p.id === id)?.full_name ?? `Пациент #${id}`
  }

  function serviceName(id: number): string {
    return services.value.find((s) => s.id === id)?.name ?? `Услуга #${id}`
  }

  return {
    doctors,
    patients,
    services,
    doctorsLoaded,
    patientsLoaded,
    servicesLoaded,
    loadingDoctors,
    loadingPatients,
    loadingServices,
    loadDoctors,
    loadPatients,
    loadServices,
    ensureAll,
    doctorName,
    patientName,
    serviceName,
  }
})