<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import AppLayout from '@/layouts/AppLayout.vue'
import { fetchDashboard } from '@/api/dashboard'
import type { Dashboard } from '@/types/api'
import { getErrorMessage } from '@/utils/errors'

const router = useRouter()
const loading = ref(true)
const data = ref<Dashboard | null>(null)

const cards = [
  { key: 'patients_count', label: 'Пациентов', route: '/patients', color: '#409eff' },
  { key: 'doctors_count', label: 'Врачей', route: '/doctors', color: '#67c23a' },
  { key: 'services_count', label: 'Услуг', route: '/services', color: '#e6a23c' },
  { key: 'appointments_today_count', label: 'Записей сегодня', route: '/appointments', color: '#909399' },
  { key: 'scheduled_today_count', label: 'Запланировано', route: '/schedule', color: '#409eff' },
  { key: 'completed_today_count', label: 'Завершено сегодня', route: '/appointments', color: '#67c23a' },
] as const

onMounted(async () => {
  try {
    data.value = await fetchDashboard()
  } catch (e) {
    ElMessage.error(getErrorMessage(e, 'Не удалось загрузить дашборд'))
  } finally {
    loading.value = false
  }
})

function open(route: string) {
  router.push(route)
}
</script>

<template>
  <AppLayout>
    <el-skeleton v-if="loading" :rows="4" animated />
    <div v-else-if="data" class="dashboard-grid">
      <el-card
        v-for="card in cards"
        :key="card.key"
        shadow="hover"
        class="stat-card"
        @click="open(card.route)"
      >
        <div class="stat-card__value" :style="{ color: card.color }">
          {{ data[card.key] }}
        </div>
        <div class="stat-card__label">{{ card.label }}</div>
      </el-card>
    </div>
    <el-empty v-else description="Нет данных" />
    <el-alert
      class="dashboard-hint"
      type="info"
      :closable="false"
      title="Быстрые действия"
      description="Разделы «Расписание» и «Записи» — для работы с приёмами; в карточке пациента — история посещений."
    />
  </AppLayout>
</template>

<style scoped>
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 16px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.15s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-card__value {
  font-size: 32px;
  font-weight: 700;
  line-height: 1.2;
}

.stat-card__label {
  margin-top: 8px;
  color: #606266;
  font-size: 14px;
}

.dashboard-hint {
  margin-top: 24px;
}
</style>