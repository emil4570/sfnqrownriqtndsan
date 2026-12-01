<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import AppLayout from '@/layouts/AppLayout.vue'
import {
  createService,
  deleteService,
  fetchServices,
  updateService,
} from '@/api/services'
import type { Service, ServiceCreate } from '@/types/api'
import { getErrorMessage } from '@/utils/errors'

const loading = ref(false)
const rows = ref<Service[]>([])
const search = ref('')

const dialogOpen = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref<FormInstance>()
const form = reactive({
  name: '',
  description: '',
  price: undefined as number | undefined,
})

const rules: FormRules = {
  name: [{ required: true, message: 'Укажите название', trigger: 'blur' }],
  price: [{ required: true, message: 'Укажите цену', trigger: 'blur' }],
}

async function load() {
  loading.value = true
  try {
    rows.value = await fetchServices(search.value.trim() || undefined)
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
  } finally {
    loading.value = false
  }
}

onMounted(load)

function openCreate() {
  editingId.value = null
  form.name = ''
  form.description = ''
  form.price = undefined
  dialogOpen.value = true
}

function openEdit(row: Service) {
  editingId.value = row.id
  form.name = row.name
  form.description = row.description ?? ''
  form.price = Number(row.price)
  dialogOpen.value = true
}

async function submit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  const payload: ServiceCreate = {
    name: form.name.trim(),
    description: form.description.trim() || null,
    price: form.price!,
  }
  try {
    if (editingId.value) {
      await updateService(editingId.value, payload)
      ElMessage.success('Услуга обновлена')
    } else {
      await createService(payload)
      ElMessage.success('Услуга создана')
    }
    dialogOpen.value = false
    await load()
  } catch (e) {
    ElMessage.error(getErrorMessage(e))
  }
}

async function remove(row: Service) {
  try {
    await ElMessageBox.confirm(`Удалить услугу «${row.name}»?`, 'Подтверждение', {
      type: 'warning',
    })
    await deleteService(row.id)
    ElMessage.success('Удалено')
    await load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(getErrorMessage(e))
  }
}
</script>

<template>
  <AppLayout>
    <div class="toolbar">
      <el-input
        v-model="search"
        placeholder="Поиск"
        clearable
        style="max-width: 280px"
        @keyup.enter="load"
        @clear="load"
      />
      <el-button @click="load">Найти</el-button>
      <el-button type="primary" @click="openCreate">Добавить услугу</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" stripe>
      <el-table-column prop="name" label="Название" min-width="180" />
      <el-table-column prop="description" label="Описание" min-width="200" show-overflow-tooltip />
      <el-table-column label="Цена" width="120">
        <template #default="{ row }">{{ row.price }} ₽</template>
      </el-table-column>
      <el-table-column label="Действия" width="160" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">Изменить</el-button>
          <el-button link type="danger" @click="remove(row)">Удалить</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog
      v-model="dialogOpen"
      :title="editingId ? 'Редактирование услуги' : 'Новая услуга'"
      width="480px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="Название" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="Описание">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="Цена, ₽" prop="price">
          <el-input-number
            v-model="form.price"
            :min="0.01"
            :precision="2"
            :step="100"
            style="width: 100%"
          />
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
}
</style>