<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'
import type {
  AppointmentCreate,
  AppointmentUpdate,
  AppointmentWithDetails,
} from '@/types/api'
import {
  createAppointment,
  fetchAppointment,
  updateAppointment,
  updateAppointmentStatus,
} from '@/api/appointments'
import { useReferenceStore } from '@/stores/reference'
import { getErrorMessage } from '@/utils/errors'
import { parseApiDateTime, toAwareIso } from '@/utils/datetime'
import {
  appointmentStatusLabels,
  appointmentStatuses,
} from '@/utils/labels'
import type { AppointmentStatus } from '@/types/api'

const props = defineProps<{
  modelValue: boolean
  appointmentId?: number | null
}>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
  saved: []
}>()

const reference = useReferenceStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const detail = ref<AppointmentWithDetails | null>(null)

const isEdit = computed(() => props.appointmentId != null)

const form = reactive({
  patient_id: undefined as number | undefined,
  doctor_id: undefined as number | undefined,
  service_id: undefined as number | undefined,
  timeRange: [] as [Date, Date] | [],
  complaints: '',
  diagnosis: '',
  recommendations: '',
  status: 'scheduled' as AppointmentStatus,
})

const rules: FormRules = {
  patient_id: [{ required: true, message: 'Выберите пациента', trigger: 'change' }],
  doctor_id: [{ required: true, message: 'Выберите врача', trigger: 'change' }],
  service_id: [{ required: true, message: 'Выберите услугу', trigger: 'change' }],
  timeRange: [
    {
      type: 'array',
      required: true,
      message: 'Укажите время приёма',
      trigger: 'change',
    },
  ],
}

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})

function resetForm() {
  form.patient_id = undefined
  form.doctor_id = undefined
  form.service_id = undefined
  form.timeRange = []
  form.complaints = ''
  form.diagnosis = ''
  form.recommendations = ''
  form.status = 'scheduled'
  detail.value = null
}

async function loadDetail() {
  if (!props.appointmentId) {
    resetForm()
    return
  }
  loading.value = true
  try {
    detail.value = await fetchAppointment(props.appointmentId)
    const a = detail.value
    form.patient_id = a.patient_id
    form.doctor_id = a.doctor_id
    form.service_id = a.service_id
    form.timeRange = [
      parseApiDateTime(a.start_time),
      parseApiDateTime(a.end_time),
    ]
    form.complaints = a.complaints ?? ''
    form.diagnosis = a.diagnosis ?? ''
    form.recommendations = a.recommendations ?? ''
    form.status = a.status
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
    visible.value = false
  } finally {
    loading.value = false
  }
}

watch(
  () => [props.modelValue, props.appointmentId] as const,
  async ([open]) => {
    if (!open) return
    await reference.ensureAll()
    await loadDetail()
  },
)

function emptyToNull(v: string): string | null {
  const t = v.trim()
  return t ? t : null
}

async function submit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (!form.timeRange || form.timeRange.length !== 2) return

  const [start, end] = form.timeRange as [Date, Date]
  const bodyBase = {
    patient_id: form.patient_id!,
    doctor_id: form.doctor_id!,
    service_id: form.service_id!,
    start_time: toAwareIso(start),
    end_time: toAwareIso(end),
    complaints: emptyToNull(form.complaints),
    diagnosis: emptyToNull(form.diagnosis),
    recommendations: emptyToNull(form.recommendations),
  }

  loading.value = true
  try {
    if (isEdit.value && props.appointmentId) {
      const patch: AppointmentUpdate = { ...bodyBase }
      const saved = await updateAppointment(props.appointmentId, patch)
      if (saved.status !== form.status) {
        await updateAppointmentStatus(props.appointmentId, {
          status: form.status,
        })
      }
    } else {
      await createAppointment(bodyBase as AppointmentCreate)
    }
    ElMessage.success(isEdit.value ? 'Запись обновлена' : 'Запись создана')
    emit('saved')
    visible.value = false
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? `Запись #${appointmentId}` : 'Новая запись'"
    width="560px"
    destroy-on-close
    @closed="resetForm"
  >
    <el-form
      ref="formRef"
      v-loading="loading"
      :model="form"
      :rules="rules"
      label-width="140px"
      label-position="top"
    >
      <el-form-item label="Пациент" prop="patient_id">
        <el-select
          v-model="form.patient_id"
          filterable
          placeholder="Пациент"
          style="width: 100%"
        >
          <el-option
            v-for="p in reference.patients"
            :key="p.id"
            :label="p.full_name"
            :value="p.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="Врач" prop="doctor_id">
        <el-select
          v-model="form.doctor_id"
          filterable
          placeholder="Врач"
          style="width: 100%"
        >
          <el-option
            v-for="d in reference.doctors"
            :key="d.id"
            :label="d.full_name"
            :value="d.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="Услуга" prop="service_id">
        <el-select
          v-model="form.service_id"
          filterable
          placeholder="Услуга"
          style="width: 100%"
        >
          <el-option
            v-for="s in reference.services"
            :key="s.id"
            :label="`${s.name} (${s.price} ₽)`"
            :value="s.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="Время приёма" prop="timeRange">
        <el-date-picker
          v-model="form.timeRange"
          type="datetimerange"
          range-separator="—"
          start-placeholder="Начало"
          end-placeholder="Конец"
          format="DD.MM.YYYY HH:mm"
          style="width: 100%"
        />
      </el-form-item>
      <el-form-item v-if="isEdit" label="Статус">
        <el-select v-model="form.status" style="width: 100%">
          <el-option
            v-for="st in appointmentStatuses"
            :key="st"
            :label="appointmentStatusLabels[st]"
            :value="st"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="Жалобы">
        <el-input v-model="form.complaints" type="textarea" :rows="2" />
      </el-form-item>
      <el-form-item label="Диагноз">
        <el-input v-model="form.diagnosis" type="textarea" :rows="2" />
      </el-form-item>
      <el-form-item label="Рекомендации">
        <el-input v-model="form.recommendations" type="textarea" :rows="2" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="visible = false">Отмена</el-button>
      <el-button type="primary" :loading="loading" @click="submit">
        {{ isEdit ? 'Сохранить' : 'Создать' }}
      </el-button>
    </template>
  </el-dialog>
</template>