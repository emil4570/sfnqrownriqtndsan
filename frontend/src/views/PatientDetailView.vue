<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import AppLayout from '@/layouts/AppLayout.vue'
import AppointmentFormDialog from '@/components/AppointmentFormDialog.vue'
import { fetchPatient, fetchPatientAppointments } from '@/api/patients'
import type { Appointment, Patient } from '@/types/api'
import { useReferenceStore } from '@/stores/reference'
import { getErrorMessage } from '@/utils/errors'
import { formatDateRu, formatDateTime } from '@/utils/datetime'
import {
  appointmentStatusLabels,
  appointmentStatusTagType,
} from '@/utils/labels'

const route = useRoute()
const router = useRouter()
const reference = useReferenceStore()

const patientId = computed(() => Number(route.params.id))
const loading = ref(true)
const patient = ref<Patient | null>(null)
const appointments = ref<Appointment[]>([])

const appointmentDialog = ref(false)
const selectedAppointmentId = ref<number | null>(null)

async function load() {
  loading.value = true
  try {
    await reference.ensureAll()
    patient.value = await fetchPatient(patientId.value)
    appointments.value = await fetchPatientAppointments(patientId.value)
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
    router.push({ name: 'patients' })
  } finally {
    loading.value = false
  }
}

onMounted(load)

function openAppointment(id: number) {
  selectedAppointmentId.value = id
  appointmentDialog.value = true
}

function onSaved() {
  load()
}
</script>

<template>
  <AppLayout>
    <el-button class="back" link type="primary" @click="router.back()">
      ← Назад
    </el-button>

    <el-skeleton v-if="loading" animated />
    <template v-else-if="patient">
      <el-card class="info-card">
        <template #header>Данные пациента</template>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="ФИО">
            {{ patient.full_name }}
          </el-descriptions-item>
          <el-descriptions-item label="Дата рождения">
            {{ formatDateRu(patient.birth_date) }}
          </el-descriptions-item>
          <el-descriptions-item label="Телефон">
            {{ patient.phone }}
          </el-descriptions-item>
          <el-descriptions-item label="Email">
            {{ patient.email || '—' }}
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <el-card class="history-card">
        <template #header>История посещений</template>
        <el-table :data="appointments" stripe empty-text="Записей пока нет">
          <el-table-column label="Время" min-width="170">
            <template #default="{ row }">
              {{ formatDateTime(row.start_time) }}
            </template>
          </el-table-column>
          <el-table-column label="Врач" min-width="140">
            <template #default="{ row }">
              {{ reference.doctorName(row.doctor_id) }}
            </template>
          </el-table-column>
          <el-table-column label="Услуга" min-width="140">
            <template #default="{ row }">
              {{ reference.serviceName(row.service_id) }}
            </template>
          </el-table-column>
          <el-table-column label="Статус" width="130">
            <template #default="{ row }: { row: Appointment }">
              <el-tag :type="appointmentStatusTagType[row.status]" size="small">
                {{ appointmentStatusLabels[row.status] }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="Действия" width="120">
            <template #default="{ row }">
              <el-button link type="primary" @click="openAppointment(row.id)">
                Открыть
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </template>

    <AppointmentFormDialog
      v-model="appointmentDialog"
      :appointment-id="selectedAppointmentId"
      @saved="onSaved"
    />
  </AppLayout>
</template>

<style scoped>
.back {
  margin-bottom: 12px;
}

.info-card {
  margin-bottom: 16px;
}
</style>