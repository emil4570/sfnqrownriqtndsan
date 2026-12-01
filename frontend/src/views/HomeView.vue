<script setup lang="ts">
import AppBanner from '../components/AppBanner.vue'
import AppHeader from '@/components/AppHeader.vue'
import AppScrollingCat from '@/components/AppScrollingCat.vue'
</script>

<template>
  <div class="site-layout">
    <AppHeader />
    <AppScrollingCat />

    <main class="page-content">
      <AppBanner />

      <!-- Наш новый каталог -->
    </main>
  </div>
</template>

<style>
@import url('https://googleapis.com');

html,
body {
  margin: 0 !important;
  padding: 0 !important;
  width: 100% !important;
  max-width: 100% !important;
  min-width: 100% !important;
  display: block !important;
  position: relative !important;
  background-color: #e6f0fa !important;
  left: 0 !important;
  transform: none !important;
  font-family: 'Inter', sans-serif !important;
  overflow-x: hidden !important;
  box-sizing: border-box;
}

.site-layout {
  display: block;
  width: 100%;
  margin: 0;
  padding: 0;
  overflow-x: hidden;
}

.page-content {
  display: block;
  width: 100%;
  padding-top: 30px;
  box-sizing: border-box;
}
</style>
