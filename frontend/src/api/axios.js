import axios from 'axios'

/**
 * Базовый клиент Axios для взаимодействия с бэкендом FastAPI.
 * Поддерживает автоматическую инъекцию Bearer JWT-токена,
 * стандартизированную обработку ошибок HTTP 4xx/5xx и централизованный перехватчик сессий.
 */
const API_BASE_URL = import.meta.env.VITE_API_URL || (import.meta.env.PROD ? '' : 'http://localhost:8000')

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  }
})

// ── REQUEST INTERCEPTOR: Инъекция Bearer JWT ─────────────────────────
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token') || sessionStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// ── RESPONSE INTERCEPTOR: Обработка HTTP 4xx / 5xx ────────────────────
apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (error.response) {
      const { status, data } = error.response

      // HTTP 401 Unauthorized: Токен истек или невалиден
      if (status === 401) {
        console.warn('[Axios Interceptor] 401 Unauthorized: сессия истекла или токен недействителен.')
        localStorage.removeItem('token')
        localStorage.removeItem('engtruck_user')
        // Оповещаем приложение о необходимости авторизации
        window.dispatchEvent(new CustomEvent('auth:unauthorized', { detail: { message: data?.detail || 'Сессия завершена' } }))
      }

      // HTTP 403 Forbidden: Ограничение ролевого доступа RBAC
      if (status === 403) {
        console.warn('[Axios Interceptor] 403 Forbidden: недостаточно прав доступа.', data?.detail)
        window.dispatchEvent(new CustomEvent('auth:forbidden', { detail: { message: data?.detail || 'Доступ ограничен' } }))
      }

      // HTTP 422 Unprocessable Entity: Ошибки валидации FastAPI Pydantic
      if (status === 422 && data?.detail) {
        let validationMsg = 'Ошибка валидации данных'
        if (Array.isArray(data.detail)) {
          validationMsg = data.detail.map(d => `${d.loc?.slice(-1)[0] || 'Поле'}: ${d.msg}`).join(', ')
        } else if (typeof data.detail === 'string') {
          validationMsg = data.detail
        }
        error.validationMessage = validationMsg
      }
    } else if (error.request) {
      console.warn('[Axios Interceptor] Сетевой сбой: сервер недоступен.', error.message)
      error.networkError = true
    }

    return Promise.reject(error)
  }
)

export default apiClient
