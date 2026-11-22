import { defineStore } from 'pinia'
import { ref } from 'vue'

/**
 * Глобальное состояние интерфейса (UI Store).
 * Нужно, чтобы главный экран мог открыть мобильную шторку навигации,
 * хотя сама шторка живёт в AppLayout: на главной странице стандартная
 * шапка скрыта, и точка входа в меню перенесена в блок аккаунта.
 */
export const useUiStore = defineStore('ui', () => {
  const isDrawerOpen = ref(false)

  function openDrawer() {
    isDrawerOpen.value = true
  }

  function closeDrawer() {
    isDrawerOpen.value = false
  }

  function toggleDrawer() {
    isDrawerOpen.value = !isDrawerOpen.value
  }

  return { isDrawerOpen, openDrawer, closeDrawer, toggleDrawer }
})

export default useUiStore
