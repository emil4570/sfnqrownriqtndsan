<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import AppLayout from '@/layouts/AppLayout.vue'
import {
  createDoctor,
  deleteDoctor,
  fetchDoctors,
  updateDoctor,
} from '@/api/doctors'
import type { Doctor, DoctorCreate, DoctorPosition } from '@/types/api'
import { getErrorMessage } from '@/utils/errors'
import {
  doctorPositionLabels,
  doctorPositions,
} from '@/utils/labels'

const router = useRouter()
const loading = ref(false)
const rows = ref<Doctor[]>([])
const search = ref('')
const positionFilter = ref<DoctorPosition | ''>('')

const dialogOpen = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref<FormInstance>()
const form = reactive<DoctorCreate>({
  full_name: '',
  position: 'therapist',
  phone: '',
})

const rules: FormRules = {
  full_name: [{ required: true, message: 'Укажите ФИО', trigger: 'blur' }],
  position: [{ required: true, message: 'Выберите должность', trigger: 'change' }],
  phone: [{ required: true, message: 'Укажите телефон', trigger: 'blur' }],
}

async function load() {
  loading.value = true
  try {
    rows.value = await fetchDoctors({
      search: search.value.trim() || undefined,
      position: positionFilter.value || undefined,
    })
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
  form.position = 'therapist'
  form.phone = ''
  dialogOpen.value = true
}

function openEdit(row: Doctor) {
  editingId.value = row.id
  form.full_name = row.full_name
  form.position = row.position
  form.phone = row.phone
  dialogOpen.value = true
}

async function submit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  try {
    if (editingId.value) {
      await updateDoctor(editingId.value, { ...form })
      ElMessage.success('Врач обновлён')
    } else {
      await createDoctor({ ...form })
      ElMessage.success('Врач создан')
    }
    dialogOpen.value = false
    await load()
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
  }
}

async function remove(row: Doctor) {
  try {
    await ElMessageBox.confirm(`Удалить врача «${row.full_name}»?`, 'Подтверждение', {
      type: 'warning',
    })
    await deleteDoctor(row.id)
    ElMessage.success('Удалено')
    await load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(getErrorMessage(e))
  }
}

function openDetail(row: Doctor) {
  router.push({ name: 'doctor-detail', params: { id: row.id } })
}
</script>

<template>
  <AppLayout>
    <div class="toolbar">
      <el-input
        v-model="search"
        placeholder="Поиск"
        clearable
        style="max-width: 240px"
        @keyup.enter="load"
        @clear="load"
      />
      <el-select
        v-model="positionFilter"
        clearable
        placeholder="Должность"
        style="width: 180px"
        @change="load"
      >
        <el-option
          v-for="pos in doctorPositions"
          :key="pos"
          :label="doctorPositionLabels[pos]"
          :value="pos"
        />
      </el-select>
      <el-button @click="load">Применить</el-button>
      <el-button type="primary" @click="openCreate">Добавить врача</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" stripe @row-dblclick="openDetail">
      <el-table-column prop="full_name" label="ФИО" min-width="180" />
      <el-table-column label="Должность" width="160">
        <template #default="{ row }: { row: Doctor }">
          {{ doctorPositionLabels[row.position] }}
        </template>
      </el-table-column>
      <el-table-column prop="phone" label="Телефон" width="140" />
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
      :title="editingId ? 'Редактирование врача' : 'Новый врач'"
      width="480px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="ФИО" prop="full_name">
          <el-input v-model="form.full_name" />
        </el-form-item>
        <el-form-item label="Должность" prop="position">
          <el-select v-model="form.position" style="width: 100%">
            <el-option
              v-for="pos in doctorPositions"
              :key="pos"
              :label="doctorPositionLabels[pos]"
              :value="pos"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Телефон" prop="phone">
          <el-input v-model="form.phone" />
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