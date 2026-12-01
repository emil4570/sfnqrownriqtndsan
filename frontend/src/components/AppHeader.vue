<script setup lang="ts">
import { onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()

// Проверяем, не залогинен ли пользователь при загрузке страницы
onMounted(() => {
  if (authStore.token) {
    authStore.fetchMe()
  }
})
</script>

<template>
  <!-- Заглушка под новую высоту шапки (150px) -->
  <div class="header-placeholder"></div>

  <header class="main-header">
    <!-- Левая часть: Логотип ужат до 150px в высоту -->
    <router-link to="/" class=".logo-link">
      <div class="logo-block">
        <img src="@/assets/kamaz-logo.png" alt="KAMAZ" class="logo-img" />
      </div>
    </router-link>

    <!-- Правая часть: Верхняя и нижняя панели -->
    <div class="content-block">
      <!-- Уменьшенная верхняя темно-серая полоса (95px) -->
      <div class="top-bar"></div>

      <!-- Компактная нижняя панель (55px) с текстом строго по центру -->
      <div class="navigation-bar">
        <!-- Пустой блок-заглушка слева для баланса сетки -->
        <div class="nav-left-spacer"></div>

        <!-- Центральный блок: Текст строго по центру экрана -->
        <nav class="nav-links">
          <router-link to="/workshops" class="nav-item">Остатки</router-link>
          <router-link to="/orders" class="nav-item">Заявки</router-link>
        </nav>

        <!-- Правый блок: Иконки у правого края -->
        <div class="actions">
          <router-link v-if="!authStore.token" to="/login" class="icon-btn user-icon">
            👤
          </router-link>

          <!-- Если токен есть — показываем имя пользователя и кнопку Выйти -->
          <div v-else class="user-profile">
            <span class="username">{{ authStore.user?.login || '...' }}</span>
            <button @click="authStore.logout" class="btn-logout">Выйти</button>
          </div>
        </div>
      </div>
    </div>
  </header>
</template>

<style scoped>
/* Новая резервная высота на странице */
/* Заглушка теперь ЖЕСТКО растянута на всю ширину экрана */
/* Заглушка под шапку */
.header-placeholder {
  display: block;
  width: 100%; /* ЗАМЕНИЛИ 100vw на 100% */
  max-width: 100%;
  height: 150px;
  margin: 0;
  padding: 0;
}

/* Главный контейнер шапки */
.main-header {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  max-width: 100%;
  height: 150px;
  display: flex;
  z-index: 9999;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.05);
  font-family: sans-serif;
  box-sizing: border-box;
}

/* Синий блок с логотипом слева адаптирован под 150px */
.logo-block {
  width: 91px; /* Пропорционально уменьшили ширину со 143px до 91px, чтобы сохранить пропорции коня */
  height: 150px;
  flex-shrink: 0;
  background-color: #0052a5; /* Синий фирменный фон на случай, если картинка прозрачная */
}

.logo-img {
  width: 100%;
  height: 100%;
  object-fit: contain; /* Картинка аккуратно впишется без искажений коня */
  position: relative;
}

.content-block {
  display: flex;
  flex-direction: column;
  flex-grow: 1;
}

/* Высота верхней серой полосы — 95px */
.top-bar {
  height: 95px;
  background-color: #ccd1d9;
}

/* Высота нижней панели — 55px */
.navigation-bar {
  height: 55px;
  background-color: #f2f5f9;
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  padding: 0 30px;
  box-sizing: border-box;
}

.nav-left-spacer {
  width: 100%;
}

/* Список ссылок — увеличили расстояние между текстом */
.nav-links {
  display: flex;
  gap: 100px; /* Ссылки стали дальше друг от друга */
  justify-content: center;
}

.nav-item {
  color: #181869;
  text-decoration: none; /* Убирает любое стандартное подчёркивание */
  font-weight: 700; /* Делаем шрифт полужирным и солидным */
  font-size: 14px;
  white-space: nowrap;
  letter-spacing: 0.5px; /* Небольшое стильное расстояние между буквами */
  transition: color 0.2s; /* Плавное изменение цвета при наведении вместо анимации линий */
}

.nav-item:hover {
  cursor:
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='32' height='32' style='font-size:24px'%3E%3Ctext y='24'%3E%E2%98%83%EF%B8%8F%3C/text%3E%3C/svg%3E")
      16 16,
    pointer;
}

/* Вместо анимации линии теперь текст будет просто мягко менять цвет */
.nav-item:hover {
  text-decoration: none; /* Анимация линии полностью отключена */
  color: #00008b; /* При наведении текст станет чуть темнее */
}

.actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  align-items: center;
}

.icon-btn {
  background: none;
  border: none;
  font-size: 20px; /* Иконки стали чуть аккуратнее */
  cursor: pointer;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background 0.2s;
}

.icon-btn:hover {
  background-color: rgba(0, 0, 0, 0.05);
}

/* Адаптивность для мобильных телефонов */
@media (max-width: 768px) {
  .navigation-bar {
    padding: 0 10px;
  }
  .nav-links {
    gap: 12px;
  }
  .nav-item {
    font-size: 11px;
  }
  .icon-btn {
    font-size: 18px;
    width: 30px;
    height: 30px;
  }
}

.user-icon {
  text-decoration: none;
  font-size: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 15px;
}

.username {
  font-weight: 600;
  font-size: 14px;
  color: #0052a5;
}

.btn-logout {
  background: transparent;
  border: 1px solid #d32f2f;
  color: #d32f2f;
  padding: 5px 10px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  font-weight: bold;
}

.btn-logout:hover {
  background: #ffebee;
}
</style>
