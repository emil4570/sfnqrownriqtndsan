<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import AppLayout from '@/layouts/AppLayout.vue'
import ScheduleTimeline from '@/components/ScheduleTimeline.vue'
import AppointmentFormDialog from '@/components/AppointmentFormDialog.vue'
import { fetchScheduleDay, fetchScheduleWeek } from '@/api/schedule'
import type { AppointmentWithDetails } from '@/types/api'
import { useReferenceStore } from '@/stores/reference'
import { getErrorMessage } from '@/utils/errors'
import { formatDateInput } from '@/utils/datetime'

const reference = useReferenceStore()

const mode = ref<'day' | 'week'>('day')
const selectedDate = ref(formatDateInput(new Date()))
const doctorId = ref<number | undefined>()
const loading = ref(false)
const appointments = ref<AppointmentWithDetails[]>([])

const anchorDate = computed(() => selectedDate.value)

const dialogOpen = ref(false)
const editId = ref<number | null>(null)

async function load() {
  loading.value = true
  try {
    if (mode.value === 'day') {
      const data = await fetchScheduleDay(selectedDate.value, doctorId.value)
      appointments.value = data.appointments
    } else {
      const data = await fetchScheduleWeek(selectedDate.value, doctorId.value)
      appointments.value = data.appointments
    }
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await reference.loadDoctors()
  await load()
})

watch([mode, selectedDate, doctorId], load)

function onSelect(item: AppointmentWithDetails) {
  editId.value = item.id
  dialogOpen.value = true
}

function openCreate() {
  editId.value = null
  dialogOpen.value = true
}

function onSaved() {
  load()
}
</script>

<template>
  <AppLayout>
    <div class="toolbar">
      <el-radio-group v-model="mode">
        <el-radio-button value="day">День</el-radio-button>
        <el-radio-button value="week">Неделя</el-radio-button>
      </el-radio-group>
      <el-date-picker
        v-model="selectedDate"
        type="date"
        value-format="YYYY-MM-DD"
        format="DD.MM.YYYY"
        placeholder="Дата"
      />
      <el-select
        v-model="doctorId"
        clearable
        filterable
        placeholder="Все врачи"
        style="width: 220px"
      >
        <el-option
          v-for="d in reference.doctors"
          :key="d.id"
          :label="d.full_name"
          :value="d.id"
        />
      </el-select>
      <el-button type="primary" :loading="loading" @click="load">
        Обновить
      </el-button>
      <el-button type="success" @click="openCreate">Новая запись</el-button>
    </div>

    <div v-loading="loading">
      <ScheduleTimeline
        :appointments="appointments"
        :mode="mode"
        :anchor-date="anchorDate"
        @select="onSelect"
      />
    </div>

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
  gap: 12px;
  margin-bottom: 16px;
  align-items: center;
}
</style>