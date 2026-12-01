<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '../stores/auth'

const username = ref('')
const password = ref('')
const errorMsg = ref('')
const isLoading = ref(false)

const authStore = useAuthStore()

const handleLogin = async () => {
  errorMsg.value = ''
  isLoading.value = true

  try {
    await authStore.login(username.value, password.value)
  } catch (error) {
    if (error instanceof Error) errorMsg.value = error.message
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="login-container">
    <div class="login-card">
      <h2>Вход в систему</h2>
      <p class="subtitle">Введите данные вашего аккаунта</p>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label>Логин</label>
          <input type="text" v-model="username" placeholder="admin" required />
        </div>

        <div class="form-group">
          <label>Пароль</label>
          <input type="password" v-model="password" placeholder="••••••••" required />
        </div>

        <!-- Вывод ошибки -->
        <p v-if="errorMsg" class="error-text">{{ errorMsg }}</p>

        <button type="submit" :disabled="isLoading" class="btn-login">
          {{ isLoading ? 'Проверка...' : 'Войти' }}
        </button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 70vh;
}

.login-card {
  background: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 400px;
  border: 1px solid #e0e0e0;
}

.login-card h2 {
  text-align: center;
  margin-top: 0;
  color: #333;
}

.subtitle {
  text-align: center;
  color: #666;
  margin-bottom: 25px;
  font-size: 14px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: 600;
  font-size: 14px;
  color: #555;
}

.form-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ccc;
  border-radius: 4px;
  box-sizing: border-box;
  font-size: 14px;
}

.form-group input:focus {
  outline: none;
  border-color: #0052a5;
}

.btn-login {
  width: 100%;
  padding: 12px;
  background: #0052a5;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-login:hover {
  background: #003d7a;
}

.btn-login:disabled {
  background: #999;
  cursor: not-allowed;
}

.error-text {
  color: #d32f2f;
  font-size: 14px;
  margin-bottom: 15px;
  text-align: center;
  background: #ffebee;
  padding: 10px;
  border-radius: 4px;
}
</style>
