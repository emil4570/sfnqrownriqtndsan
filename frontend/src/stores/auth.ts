import { defineStore } from 'pinia'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { getData, postData } from '@/api'
import type { User } from '@/interfaces'

interface LoginResponse {
  access_token: string
  token_type: string
}

export const useAuthStore = defineStore('auth', () => {
  const router = useRouter()

  // Токен берем из localStorage (если он там уже есть), чтобы не разлогиниваться при обновлении страницы
  const token = ref<string | null>(localStorage.getItem('token'))
  const user = ref<User | null>(null)

  // 1. ФУНКЦИЯ ВХОДА
  const login = async (username: string, password: string) => {
    // FastAPI (OAuth2PasswordRequestForm) требует формат form-urlencoded, а не JSON!
    const formData = new URLSearchParams()
    formData.append('username', username)
    formData.append('password', password)

    try {
      const response = await postData<LoginResponse>('auth/login', formData)

      token.value = response.access_token
      localStorage.setItem('token', response.access_token) // Сохраняем токен

      await fetchMe() // Загружаем данные пользователя
      router.push('/') // Перекидываем на главную
    } catch (error) {
      console.log('Ошибка!!!', error)
      throw error
    }
  }

  // 2. ПОЛУЧЕНИЕ ДАННЫХ ПОЛЬЗОВАТЕЛЯ (GET /auth/me)
  const fetchMe = async () => {
    if (!token.value) return
    try {
      user.value = await getData<User>('/auth/me')
    } catch (error) {
      console.error('Ошибка получения данных пользователя:', error)
    }
  }

  // 3. ВЫХОД
  const logout = () => {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    router.push('/login')
  }

  return { token, user, login, logout, fetchMe }
})
