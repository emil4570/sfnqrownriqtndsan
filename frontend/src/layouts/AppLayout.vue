<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Calendar,
  FirstAidKit,
  HomeFilled,
  Notebook,
  User,
  UserFilled,
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const active = computed(() => {
  const p = route.path
  if (p.startsWith('/patients')) return '/patients'
  if (p.startsWith('/doctors')) return '/doctors'
  return p
})

const items = [
  { index: '/', label: 'Главная', icon: HomeFilled },
  { index: '/patients', label: 'Пациенты', icon: User },
  { index: '/doctors', label: 'Врачи', icon: UserFilled },
  { index: '/services', label: 'Услуги', icon: FirstAidKit },
  { index: '/appointments', label: 'Записи', icon: Notebook },
  { index: '/schedule', label: 'Расписание', icon: Calendar },
]

function onSelect(index: string) {
  router.push(index)
}
</script>

<template>
  <el-container class="app-layout">
    <el-aside width="240px" class="app-aside">
      <div class="brand">
        <span class="brand-icon">🦷</span>
        <div>
          <strong class="brand-title">Стоматология</strong>
          <div class="brand-sub">Администратор</div>
        </div>
      </div>
      <el-menu
        :default-active="active"
        class="app-menu"
        @select="onSelect"
      >
        <el-menu-item
          v-for="item in items"
          :key="item.index"
          :index="item.index"
        >
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="app-header" height="64px">
        <h1 class="page-title">{{ route.meta.title }}</h1>
      </el-header>
      <el-main class="app-main">
        <slot />
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.app-layout {
  min-height: 100vh;
}

.app-aside {
  background: #0f2942;
  color: #fff;
  display: flex;
  flex-direction: column;
}

.brand {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 20px 16px 12px;
}

.brand-icon {
  font-size: 28px;
}

.brand-title {
  display: block;
  font-size: 16px;
  font-weight: 600;
  color: #fff;
}

.brand-sub {
  font-size: 12px;
  color: #9eb4cc;
}

.app-menu {
  border-right: none;
  background: transparent;
  flex: 1;
}

.app-menu :deep(.el-menu-item) {
  color: #c5d5e8;
}

.app-menu :deep(.el-menu-item.is-active) {
  background: rgba(64, 158, 255, 0.2);
  color: #fff;
}

.app-header {
  display: flex;
  align-items: center;
  border-bottom: 1px solid #ebeef5;
  background: #fff;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.app-main {
  background: #f5f7fa;
  min-height: calc(100vh - 64px);
}
</style>