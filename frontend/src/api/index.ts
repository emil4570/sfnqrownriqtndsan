import axios, { type AxiosError } from 'axios'
import router from '@/router'
import { useAuthStore } from '@/stores/auth.ts'

export const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    router.push('/login')
    return Promise.reject(error)
  },
)

api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (axios.isAxiosError(error)) {
      const axiosError = error as AxiosError<{ detail?: string }>

      if (axiosError.response && axiosError.response.status === 401) {
        const authStore = useAuthStore()
        authStore.logout()
        throw Error('Unauthorized')
      }
      if (axiosError.response) {
        // Сервер ответил кодом 4xx / 5xx
        console.log(
          `Ошибка сервера (${axiosError.response.status}):`,
          axiosError.response?.data?.detail || 'unknown error',
        )
        throw Error(`${axiosError.response?.data?.detail}`)
      } else {
        // Ошибка на клиенте при настройке запроса
        console.error('Ошибка конфигурации:', axiosError.message)
        throw Error(axiosError.message)
      }
    } else {
      const jsError = error as Error
      console.error('Непредвиденная системная ошибка:', jsError.message)
      Promise.reject(jsError.message)
    }
  },
)

export async function getData<T>(url: string, params: object = {}) {
  const result = await api.get<T>(url, {
    params: params,
  })
  return result.data
}

export async function postData<T>(url: string, payload: object = {}, params: object = {}) {
  const result = await api.post<T>(url, payload, {
    params: params,
  })
  return result.data
}
