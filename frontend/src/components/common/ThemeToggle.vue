<template>
  <button
    type="button"
    class="theme-toggle-btn group relative flex items-center justify-center w-10 h-10 rounded-xl border border-amber-600/40 bg-amber-950/30 hover:bg-amber-900/40 text-amber-300 dark:text-amber-400 shadow-md transition-all duration-300 hover:scale-105 active:scale-95 focus:outline-none focus:ring-2 focus:ring-amber-500/50"
    :title="themeStore.isDark ? 'Переключить на светлую тему (Свиток)' : 'Переключить на темную тему (Таверна)'"
    @click="themeStore.toggleTheme"
  >
    <!-- Иконка Луны (Темная тема) -->
    <span
      v-if="themeStore.isDark"
      class="text-lg transition-transform duration-500 transform group-hover:rotate-12"
      aria-hidden="true"
    >
      🌙
    </span>

    <!-- Иконка Солнца (Светлая тема) -->
    <span
      v-else
      class="text-lg text-amber-600 transition-transform duration-500 transform group-hover:rotate-45"
      aria-hidden="true"
    >
      ☀️
    </span>

    <!-- Всплывающая подсказка -->
    <span
      class="pointer-events-none absolute -bottom-8 left-1/2 -translate-x-1/2 opacity-0 group-hover:opacity-100 transition-opacity duration-200 text-[11px] whitespace-nowrap bg-black/85 text-amber-200 px-2 py-0.5 rounded shadow border border-amber-600/30 z-50"
    >
      {{ themeStore.isDark ? 'Темная тема' : 'Светлая тема' }}
    </span>
  </button>
</template>

<script setup>
import { useThemeStore } from '../../stores/theme'

const themeStore = useThemeStore()
</script>

<style scoped>
.theme-toggle-btn {
  backdrop-filter: blur(8px);
}
</style>
