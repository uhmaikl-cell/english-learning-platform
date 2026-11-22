import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

/**
 * Хранилище управления темами оформления (Pinia Theme Store).
 * Обеспечивает реактивное переключение Темной («Таверна / Dark Fantasy»)
 * и Светлой («Светлый Свиток / Parchment Light») тем.
 * Синхронизирует класс 'dark' на <html> и персистентно сохраняет выбор в LocalStorage.
 */
export const useThemeStore = defineStore('theme', () => {
  // ── State ───────────────────────────────────────────────────────────
  const currentTheme = ref('dark')

  // ── Getters ─────────────────────────────────────────────────────────
  const isDark = computed(() => currentTheme.value === 'dark')

  // ── Actions ─────────────────────────────────────────────────────────

  function applyThemeToDom(theme) {
    const root = document.documentElement
    if (theme === 'dark') {
      root.classList.add('dark')
      root.classList.remove('light')
      root.setAttribute('data-theme', 'dark')
      root.style.colorScheme = 'dark'
    } else {
      root.classList.remove('dark')
      root.classList.add('light')
      root.setAttribute('data-theme', 'light')
      root.style.colorScheme = 'light'
    }
  }

  function setTheme(theme) {
    if (theme !== 'dark' && theme !== 'light') return
    currentTheme.value = theme
    localStorage.setItem('engtruck_theme', theme)
    applyThemeToDom(theme)
  }

  function toggleTheme() {
    const newTheme = currentTheme.value === 'dark' ? 'light' : 'dark'
    setTheme(newTheme)
  }

  function initTheme() {
    const saved = localStorage.getItem('engtruck_theme')
    if (saved === 'dark' || saved === 'light') {
      currentTheme.value = saved
    } else {
      // Проверка системных настроек пользователя
      const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
      currentTheme.value = prefersDark ? 'dark' : 'dark' // По умолчанию в игре Dark Fantasy
    }
    applyThemeToDom(currentTheme.value)
  }

  return {
    currentTheme,
    isDark,
    setTheme,
    toggleTheme,
    initTheme
  }
})
