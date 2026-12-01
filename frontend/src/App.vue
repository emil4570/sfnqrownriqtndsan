<script setup lang="ts">
import AppHeader from './components/AppHeader.vue'
import AppScrollingCat from './components/AppScrollingCat.vue'
</script>

<template>
  <div class="site-layout">
    <AppHeader />
    <AppScrollingCat />
    <main class="page-content">
      <router-view />
    </main>
  </div>
</template>

<style>
@import url('https://googleapis.com');

/* Убираем жесткий фон отсюда, оставляем только базовые настройки */
html,
body,
#app {
  margin: 0 !important;
  padding: 0 !important;
  width: 100% !important;
  max-width: 100% !important;
  min-width: 100% !important;
  display: block !important;
  position: relative !important;
  /* background-color: #e6f0fa !important;  < Эмиль радуйся, удалил один из импортант */
  left: 0 !important;
  transform: none !important;
  font-family: 'Inter', sans-serif !important;
  overflow-x: hidden !important;
  box-sizing: border-box;
}

/* Сайт занимает всю высоту экрана */
.site-layout {
  display: block;
  width: 100%;
  margin: 0;
  padding: 0;
  overflow-x: hidden;
  transition: background-color 0.3s ease; /* Плавная смена фона */
}

.page-content {
  display: block;
  width: 100%;
  box-sizing: border-box;
}
</style>
