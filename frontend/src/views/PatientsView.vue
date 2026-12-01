<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import AppLayout from '@/layouts/AppLayout.vue'
import {
  createPatient,
  deletePatient,
  fetchPatients,
  updatePatient,
} from '@/api/patients'
import type { Patient, PatientCreate } from '@/types/api'
import { getErrorMessage } from '@/utils/errors'
import { formatDateRu } from '@/utils/datetime'

const router = useRouter()
const loading = ref(false)
const rows = ref<Patient[]>([])
const search = ref('')

const dialogOpen = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref<FormInstance>()
const form = reactive<PatientCreate>({
  full_name: '',
  birth_date: '',
  phone: '',
  email: '',
})

const rules: FormRules = {
  full_name: [{ required: true, message: 'Укажите ФИО', trigger: 'blur' }],
  birth_date: [{ required: true, message: 'Укажите дату рождения', trigger: 'change' }],
  phone: [{ required: true, message: 'Укажите телефон', trigger: 'blur' }],
}

async function load() {
  loading.value = true
  try {
    rows.value = await fetchPatients(search.value.trim() || undefined)
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
  } finally {
    loading.value = false
  }
}

onMounted(load)

function openCreate() {
  editingId.value = null
  form.full_name = ''
  form.birth_date = ''
  form.phone = ''
  form.email = ''
  dialogOpen.value = true
}

function openEdit(row: Patient) {
  editingId.value = row.id
  form.full_name = row.full_name
  form.birth_date = row.birth_date
  form.phone = row.phone
  form.email = row.email ?? ''
  dialogOpen.value = true
}

async function submit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  const payload: PatientCreate = {
    full_name: form.full_name.trim(),
    birth_date: form.birth_date,
    phone: form.phone.trim(),
    email: form.email?.trim() ? form.email.trim() : null,
  }
  try {
    if (editingId.value) {
      await updatePatient(editingId.value, payload)
      ElMessage.success('Пациент обновлён')
    } else {
      await createPatient(payload)
      ElMessage.success('Пациент создан')
    }
    dialogOpen.value = false
    await load()
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
  }
}

async function remove(row: Patient) {
  try {
    await ElMessageBox.confirm(
      `Удалить пациента «${row.full_name}»?`,
      'Подтверждение',
      { type: 'warning' },
    )
    await deletePatient(row.id)
    ElMessage.success('Удалено')
    await load()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(getErrorMessage(e))
    }
  }
}

function openDetail(row: Patient) {
  router.push({ name: 'patient-detail', params: { id: row.id } })
}
</script>

<template>
  <AppLayout>
    <div class="toolbar">
      <el-input
        v-model="search"
        placeholder="Поиск по ФИО или телефону"
        clearable
        style="max-width: 320px"
        @keyup.enter="load"
        @clear="load"
      />
      <el-button @click="load">Найти</el-button>
      <el-button type="primary" @click="openCreate">Добавить пациента</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" stripe @row-dblclick="openDetail">
      <el-table-column prop="full_name" label="ФИО" min-width="180" />
      <el-table-column label="Дата рождения" width="140">
        <template #default="{ row }">{{ formatDateRu(row.birth_date) }}</template>
      </el-table-column>
      <el-table-column prop="phone" label="Телефон" width="140" />
      <el-table-column prop="email" label="Email" min-width="160" />
      <el-table-column label="Действия" width="220" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDetail(row)">Карточка</el-button>
          <el-button link type="primary" @click="openEdit(row)">Изменить</el-button>
          <el-button link type="danger" @click="remove(row)">Удалить</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog
      v-model="dialogOpen"
      :title="editingId ? 'Редактирование пациента' : 'Новый пациент'"
      width="480px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="140px">
        <el-form-item label="ФИО" prop="full_name">
          <el-input v-model="form.full_name" />
        </el-form-item>
        <el-form-item label="Дата рождения" prop="birth_date">
          <el-date-picker
            v-model="form.birth_date"
            type="date"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="Телефон" prop="phone">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="Email">
          <el-input v-model="form.email" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogOpen = false">Отмена</el-button>
        <el-button type="primary" @click="submit">Сохранить</el-button>
      </template>
    </el-dialog>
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