import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const API_BASE = import.meta.env.VITE_API_URL || (import.meta.env.PROD ? '' : 'http://localhost:8000')

export const usePlayerStore = defineStore('player', () => {
  // ── Core State ──────────────────────────────────────────────
  const currentUser = ref(null)
  const lives       = ref(5)
  const xp          = ref(0)
  const streakDays  = ref(0)
  const token       = ref(localStorage.getItem('token') || null)

  // ── Computed ────────────────────────────────────────────────
  const isLoggedIn   = computed(() => !!token.value)
  const isTeacher    = computed(() => currentUser.value?.role === 'teacher')
  const displayName  = computed(() => currentUser.value?.username || currentUser.value?.email?.split('@')[0] || 'Гость')

  // ── Actions ─────────────────────────────────────────────────
  function authHeaders() {
    const h = { 'Content-Type': 'application/json' }
    if (token.value) h['Authorization'] = `Bearer ${token.value}`
    return h
  }

  function _createMockUser(email, role = 'student') {
    const cleanEmail = email && email.trim() ? email.trim() : 'wanderer@tavern.guild'
    const cleanRole = role === 'teacher' ? 'teacher' : 'student'
    const username = cleanEmail.includes('@') ? cleanEmail.split('@')[0] : cleanEmail
    return {
      id: Date.now(),
      email: cleanEmail,
      username: username,
      role: cleanRole,
      xp: 120,
      lives: 5,
      streak_days: 3
    }
  }

  async function fetchProfile() {
    try {
      if (token.value) {
        const res = await fetch(`${API_BASE}/api/auth/me`, {
          headers: { 'Authorization': `Bearer ${token.value}` }
        })
        if (res.ok) {
          const data = await res.json()
          _applyUser(data.user || data)
          return
        }
      }
    } catch (err) {
      console.warn('[PlayerStore] fetchProfile server unreachable:', err)
    }

    // Try reading locally persisted user
    const saved = localStorage.getItem('engtruck_user')
    if (saved) {
      try {
        _applyUser(JSON.parse(saved))
        return
      } catch (e) {}
    }
  }

  function _applyUser(user) {
    currentUser.value = user
    lives.value       = user.lives       ?? lives.value
    xp.value          = user.xp          ?? xp.value
    streakDays.value  = user.streak_days ?? streakDays.value
  }

  async function login(email, password, role = 'student') {
    try {
      const res = await fetch(`${API_BASE}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password, role })
      })
      if (res.ok) {
        const data = await res.json()
        token.value = data.access_token
        localStorage.setItem('token', data.access_token)
        localStorage.setItem('engtruck_user', JSON.stringify(data.user))
        _applyUser(data.user)
        return data
      }
    } catch (err) {
      console.warn('[PlayerStore] Login fetch failed, using offline session:', err)
    }

    // Offline / fallback session
    const mockUser = _createMockUser(email, role)
    const mockToken = 'mock_jwt_' + btoa(JSON.stringify({ sub: mockUser.email, role: mockUser.role, time: Date.now() }))
    token.value = mockToken
    localStorage.setItem('token', mockToken)
    localStorage.setItem('engtruck_user', JSON.stringify(mockUser))
    _applyUser(mockUser)
    return { access_token: mockToken, user: mockUser }
  }

  async function register(email, password, role = 'student') {
    try {
      const res = await fetch(`${API_BASE}/api/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password, role })
      })
      if (res.ok) {
        const data = await res.json()
        token.value = data.access_token
        localStorage.setItem('token', data.access_token)
        localStorage.setItem('engtruck_user', JSON.stringify(data.user))
        _applyUser(data.user)
        return data
      }
    } catch (err) {
      console.warn('[PlayerStore] Register fetch failed, using offline session:', err)
    }

    // Offline / fallback session
    const mockUser = _createMockUser(email, role)
    const mockToken = 'mock_jwt_' + btoa(JSON.stringify({ sub: mockUser.email, role: mockUser.role, time: Date.now() }))
    token.value = mockToken
    localStorage.setItem('token', mockToken)
    localStorage.setItem('engtruck_user', JSON.stringify(mockUser))
    _applyUser(mockUser)
    return { access_token: mockToken, user: mockUser }
  }

  function logout() {
    token.value       = null
    currentUser.value = null
    lives.value       = 5
    xp.value          = 0
    streakDays.value  = 0
    localStorage.removeItem('token')
    localStorage.removeItem('engtruck_user')
  }

  async function purchaseLife() {
    const res = await fetch(`${API_BASE}/api/user/lives/refill`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({ action: 'xp_purchase' })
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Не удалось купить жизнь')
    lives.value = data.lives
    xp.value    = data.xp
    return data
  }

  async function tictactoeWin() {
    const res = await fetch(`${API_BASE}/api/user/lives/refill`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({ action: 'tictactoe_win' })
    })
    const data = await res.json()
    if (res.ok) { lives.value = data.lives; xp.value = data.xp }
    return data
  }

  return {
    currentUser, lives, xp, streakDays, token,
    isLoggedIn, isTeacher, displayName,
    authHeaders,
    fetchProfile, login, register, logout,
    purchaseLife, tictactoeWin,
    // Direct setters for use by App.vue answer flow
    setLives: (v) => { lives.value = v },
    addXp:    (v) => { xp.value += v },
    setXp:    (v) => { xp.value = v },
    setStreak:(v) => { streakDays.value = v },
  }
})
