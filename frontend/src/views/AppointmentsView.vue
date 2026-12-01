<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import AppLayout from '@/layouts/AppLayout.vue'
import AppointmentFormDialog from '@/components/AppointmentFormDialog.vue'
import { fetchAppointments } from '@/api/appointments'
import type { Appointment, AppointmentStatus } from '@/types/api'
import { useReferenceStore } from '@/stores/reference'
import { getErrorMessage } from '@/utils/errors'
import { formatDateTime, toAwareIso } from '@/utils/datetime'
import {
  appointmentStatusLabels,
  appointmentStatusTagType,
  appointmentStatuses,
} from '@/utils/labels'

const reference = useReferenceStore()
const loading = ref(false)
const rows = ref<Appointment[]>([])

const filters = reactive({
  patient_id: undefined as number | undefined,
  doctor_id: undefined as number | undefined,
  service_id: undefined as number | undefined,
  status: undefined as AppointmentStatus | undefined,
  dateRange: [] as [Date, Date] | [],
})

const dialogOpen = ref(false)
const editId = ref<number | null>(null)

async function load() {
  loading.value = true
  try {
    await reference.ensureAll()
    const params: Record<string, unknown> = {}
    if (filters.patient_id) params.patient_id = filters.patient_id
    if (filters.doctor_id) params.doctor_id = filters.doctor_id
    if (filters.service_id) params.service_id = filters.service_id
    if (filters.status) params.status = filters.status
    if (filters.dateRange.length === 2) {
      params.date_from = toAwareIso(filters.dateRange[0])
      params.date_to = toAwareIso(filters.dateRange[1])
    }
    rows.value = await fetchAppointments(params)
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
  } finally {
    loading.value = false
  }
}

onMounted(load)

function openCreate() {
  editId.value = null
  dialogOpen.value = true
}

function openEdit(row: Appointment) {
  editId.value = row.id
  dialogOpen.value = true
}

function resetFilters() {
  filters.patient_id = undefined
  filters.doctor_id = undefined
  filters.service_id = undefined
  filters.status = undefined
  filters.dateRange = []
  load()
}

function onSaved() {
  load()
  reference.loadPatients(true)
  reference.loadDoctors(true)
  reference.loadServices(true)
}
</script>

<template>
  <AppLayout>
    <div class="toolbar">
      <el-select
        v-model="filters.patient_id"
        clearable
        filterable
        placeholder="Пациент"
        style="width: 160px"
      >
        <el-option
          v-for="p in reference.patients"
          :key="p.id"
          :label="p.full_name"
          :value="p.id"
        />
      </el-select>
      <el-select
        v-model="filters.doctor_id"
        clearable
        filterable
        placeholder="Врач"
        style="width: 160px"
      >
        <el-option
          v-for="d in reference.doctors"
          :key="d.id"
          :label="d.full_name"
          :value="d.id"
        />
      </el-select>
      <el-select
        v-model="filters.service_id"
        clearable
        filterable
        placeholder="Услуга"
        style="width: 160px"
      >
        <el-option
          v-for="s in reference.services"
          :key="s.id"
          :label="s.name"
          :value="s.id"
        />
      </el-select>
      <el-select
        v-model="filters.status"
        clearable
        placeholder="Статус"
        style="width: 150px"
      >
        <el-option
          v-for="st in appointmentStatuses"
          :key="st"
          :label="appointmentStatusLabels[st]"
          :value="st"
        />
      </el-select>
      <el-date-picker
        v-model="filters.dateRange"
        type="datetimerange"
        range-separator="—"
        start-placeholder="С"
        end-placeholder="По"
      />
      <el-button type="primary" @click="load">Применить</el-button>
      <el-button @click="resetFilters">Сбросить</el-button>
      <el-button type="success" @click="openCreate">Новая запись</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" stripe>
      <el-table-column label="Начало" min-width="160">
        <template #default="{ row }">{{ formatDateTime(row.start_time) }}</template>
      </el-table-column>
      <el-table-column label="Окончание" min-width="160">
        <template #default="{ row }">{{ formatDateTime(row.end_time) }}</template>
      </el-table-column>
      <el-table-column label="Пациент" min-width="140">
        <template #default="{ row }">
          {{ reference.patientName(row.patient_id) }}
        </template>
      </el-table-column>
      <el-table-column label="Врач" min-width="140">
        <template #default="{ row }">
          {{ reference.doctorName(row.doctor_id) }}
        </template>
      </el-table-column>
      <el-table-column label="Услуга" min-width="120">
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
      <el-table-column label="Действия" width="120" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">Изменить</el-button>
        </template>
      </el-table-column>
    </el-table>

    <AppointmentFormDialog
      v-model="dialogOpen"
      :appointment-id="editId"
      @saved="onSaved"
    />
  </AppLayout>
</template>

<style scoped>
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 16px;
  align-items: center;
}
</style>