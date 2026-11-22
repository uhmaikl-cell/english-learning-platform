<template>
  <div class="app-wood-background min-h-screen w-full flex flex-col text-[var(--text-main)] transition-colors duration-300 relative overflow-x-hidden">
    <!-- Шапка приложения (Header). На главной экран таверны полноэкранный,
         поэтому стандартная панель скрыта — навигация идёт через сцену. -->
    <AppHeader
      v-if="!isImmersiveRoute"
      :lives="playerStore.lives"
      :xp="playerStore.xp"
      :streak-days="playerStore.streakDays"
      :dictionary-count="dictionaryCount"
      @toggle-drawer="uiStore.toggleDrawer()"
    />

    <!-- Мобильная шторка (Drawer) -->
    <AppDrawer
      :is-open="uiStore.isDrawerOpen"
      :user-stats="{ lives: playerStore.lives, xp: playerStore.xp, streak_days: playerStore.streakDays }"
      :dictionary-count="dictionaryCount"
      @close="uiStore.closeDrawer()"
    />

    <!-- Основная рабочая область страницы -->
    <main
      class="flex-1 w-full relative z-10 flex flex-col"
      :class="isImmersiveRoute ? 'pb-0' : 'pb-16 md:pb-6'"
    >
      <slot />
    </main>

    <!-- Нижняя мобильная панель (Bottom Navigation, md:hidden) -->
    <AppBottomNav
      v-if="authStore.isAuthenticated"
      :dictionary-count="dictionaryCount"
      @open-profile="uiStore.openDrawer()"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { usePlayerStore } from '../../stores/player'
import { useThemeStore } from '../../stores/theme'
import { useUiStore } from '../../stores/ui'
import AppHeader from './AppHeader.vue'
import AppDrawer from './AppDrawer.vue'
import AppBottomNav from './AppBottomNav.vue'

defineProps({
  dictionaryCount: { type: Number, default: 0 }
})

const route = useRoute()
const authStore = useAuthStore()
const playerStore = usePlayerStore()
const themeStore = useThemeStore()
const uiStore = useUiStore()

/**
 * Погружение (immersive) включается только на главной сцене таверны.
 * Все остальные разделы сохраняют привычную шапку с навигацией и статами.
 */
const isImmersiveRoute = computed(() => route.name === 'Home')

// При смене маршрута шторка не должна оставаться открытой «поверх» страницы
watch(() => route.fullPath, () => uiStore.closeDrawer())

onMounted(() => {
  themeStore.initTheme()
})
</script>
