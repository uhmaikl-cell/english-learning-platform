import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import apiClient from '../api/axios'

/**
 * Глобальное хранилище аутентификации и сессии (Pinia Auth Store).
 * Управляет жизненным циклом JWT, профилем пользователя, ролями (Student/Teacher/Admin)
 * и синхронизацией с LocalStorage.
 */
export const useAuthStore = defineStore('auth', () => {
  // ── State ───────────────────────────────────────────────────────────
  const user = ref(JSON.parse(localStorage.getItem('engtruck_user') || 'null'))
  const token = ref(localStorage.getItem('token') || null)
  const isLoading = ref(false)
  const authError = ref(null)

  // ── Getters ─────────────────────────────────────────────────────────
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const isTeacher = computed(() => user.value?.role === 'teacher' || user.value?.role === 'admin')
  const isAdmin = computed(() => user.value?.role === 'admin')
  const userRole = computed(() => user.value?.role || 'guest')
  const userDisplayName = computed(() => {
    if (!user.value) return 'Гость'
    return user.value.username || user.value.email?.split('@')[0] || 'Путник'
  })
  const userAvatar = computed(() => {
    if (isTeacher.value) return '🧙‍♂️'
    if (isAdmin.value) return '👑'
    return '⚔️'
  })

  // ── Helper functions ────────────────────────────────────────────────
  function setSession(newToken, newUser) {
    token.value = newToken
    user.value = newUser
    localStorage.setItem('token', newToken)
    localStorage.setItem('engtruck_user', JSON.stringify(newUser))
    authError.value = null
  }

  function clearSession() {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('engtruck_user')
  }

  function _createOfflineFallbackUser(email, role = 'student', username = '') {
    const cleanEmail = email && email.trim() ? email.trim() : 'wanderer@guild.by'
    const name = username || (cleanEmail.includes('@') ? cleanEmail.split('@')[0] : cleanEmail)
    return {
      id: Date.now(),
      email: cleanEmail,
      username: name,
      role: role === 'teacher' ? 'teacher' : 'student',
      xp: 150,
      lives: 5,
      streak_days: 3,
      is_active: true
    }
  }

  // ── Actions ─────────────────────────────────────────────────────────

  /**
   * Вход в систему (POST /api/auth/login)
   */
  async function login(email, password, preferredRole = 'student') {
    isLoading.value = true
    authError.value = null
    try {
      const response = await apiClient.post('/api/auth/login', {
        email: email.trim(),
        password: password
      })

      const data = response.data
      const receivedToken = data.access_token
      const receivedUser = data.user || {
        id: data.user_id || 1,
        email: data.email || email,
        username: email.split('@')[0],
        role: data.role || preferredRole,
        lives: 5,
        xp: 0,
        streak_days: 1
      }

      setSession(receivedToken, receivedUser)
      return { success: true, user: receivedUser }
    } catch (err) {
      console.warn('[AuthStore] Login failed against backend API:', err)
      const errorMsg = err.response?.data?.detail || err.validationMessage || err.message || 'Ошибка входа'
      authError.value = errorMsg

      // В случае сбоя сети / работы в офлайн-режиме учебного стенда создаем устойчивую локальную сессию
      if (err.networkError || !err.response) {
        console.info('[AuthStore] Сервер недоступен. Активирована автономная сессия для стенда.')
        const offlineUser = _createOfflineFallbackUser(email, preferredRole)
        const mockToken = 'mock_jwt_session_' + btoa(JSON.stringify({ sub: offlineUser.email, role: offlineUser.role, iat: Date.now() }))
        setSession(mockToken, offlineUser)
        return { success: true, user: offlineUser, offline: true }
      }

      throw new Error(errorMsg)
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Регистрация нового аккаунта (POST /api/auth/register)
   */
  async function register(email, username, password, role = 'student') {
    isLoading.value = true
    authError.value = null
    try {
      const response = await apiClient.post('/api/auth/register', {
        email: email.trim(),
        username: username.trim(),
        password: password,
        role: role
      })

      const registeredUser = response.data
      // После успешной регистрации сразу авторизуем
      return await login(email, password, role)
    } catch (err) {
      console.warn('[AuthStore] Registration failed:', err)
      const errorMsg = err.response?.data?.detail || err.validationMessage || err.message || 'Ошибка регистрации'
      authError.value = errorMsg

      // Офлайн-фоллбек
      if (err.networkError || !err.response) {
        const offlineUser = _createOfflineFallbackUser(email, role, username)
        const mockToken = 'mock_jwt_session_' + btoa(JSON.stringify({ sub: offlineUser.email, role: offlineUser.role }))
        setSession(mockToken, offlineUser)
        return { success: true, user: offlineUser, offline: true }
      }

      throw new Error(errorMsg)
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Получение актуального профиля пользователя (GET /api/auth/me)
   */
  async function fetchProfile() {
    if (!token.value) return null
    try {
      const response = await apiClient.get('/api/auth/me')
      const updatedUser = response.data.user || response.data
      user.value = { ...user.value, ...updatedUser }
      localStorage.setItem('engtruck_user', JSON.stringify(user.value))
      return user.value
    } catch (err) {
      console.warn('[AuthStore] fetchProfile warning:', err.message)
      return user.value
    }
  }

  /**
   * Выход из системы
   */
  function logout() {
    clearSession()
  }

  /**
   * Инициализация при запуске SPA
   */
  async function initAuth() {
    if (token.value) {
      await fetchProfile()
    }
  }

  return {
    // State
    user,
    token,
    isLoading,
    authError,
    // Getters
    isAuthenticated,
    isTeacher,
    isAdmin,
    userRole,
    userDisplayName,
    userAvatar,
    // Actions
    login,
    register,
    fetchProfile,
    logout,
    initAuth,
    setSession,
    clearSession
  }
})
