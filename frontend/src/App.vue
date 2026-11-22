<template>
  <div :class="[themeStore.currentTheme, 'min-h-screen w-full select-none transition-colors duration-300 relative font-sans']">
    <!-- Для страниц авторизации (/login, /register) отображаем чистый экран -->
    <router-view v-if="isAuthRoute" />

    <!-- Для внутренних страниц платформы отображаем адаптивный каркас (Header, Drawer, Nav) -->
    <AppLayout v-else :dictionary-count="dictionaryWordsCount">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </AppLayout>

    <!-- Глобальное уведомление об ошибках доступа (HTTP 403 Forbidden / RBAC) -->
    <transition name="slide-down">
      <div
        v-if="toastMessage"
        class="fixed top-20 right-4 sm:right-6 z-50 p-4 max-w-md rounded-2xl border border-red-500/60 bg-red-950/95 text-red-200 text-xs sm:text-sm shadow-2xl backdrop-blur-md flex items-start gap-3"
      >
        <span class="text-xl leading-none">🛡️</span>
        <div class="flex-1 font-medium leading-relaxed">
          {{ toastMessage }}
        </div>
        <button
          type="button"
          class="text-zinc-400 hover:text-white transition ml-2"
          @click="toastMessage = ''"
        >
          ✕
        </button>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useThemeStore } from './stores/theme'
import { useAuthStore } from './stores/auth'
import { usePlayerStore } from './stores/player'
import AppLayout from './components/layout/AppLayout.vue'

const route = useRoute()
const themeStore = useThemeStore()
const authStore = useAuthStore()
const playerStore = usePlayerStore()

const toastMessage = ref('')
let toastTimer = null

const isAuthRoute = computed(() => {
  return route.path === '/login' || route.path === '/register'
})

const dictionaryWordsCount = ref(3)

function handleForbiddenEvent(event) {
  toastMessage.value = event.detail?.message || 'Доступ ограничен (HTTP 403 Forbidden)'
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    toastMessage.value = ''
  }, 5000)
}

function handleUnauthorizedEvent(event) {
  toastMessage.value = event.detail?.message || 'Сессия истекла. Пожалуйста, выполните вход.'
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    toastMessage.value = ''
  }, 4000)
}

onMounted(() => {
  themeStore.initTheme()
  authStore.initAuth()
  playerStore.fetchProfile()

  window.addEventListener('auth:forbidden', handleForbiddenEvent)
  window.addEventListener('auth:unauthorized', handleUnauthorizedEvent)
})

onUnmounted(() => {
  window.removeEventListener('auth:forbidden', handleForbiddenEvent)
  window.removeEventListener('auth:unauthorized', handleUnauthorizedEvent)
})
</script>

<style>
/* Глобальные переходы */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
