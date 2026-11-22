<template>
  <nav class="md:hidden fixed bottom-0 left-0 right-0 z-30 h-16 border-t border-amber-600/30 bg-[var(--bg-navbar)] backdrop-blur-lg flex items-center justify-around px-2 shadow-lg transition-colors duration-300">
    <router-link
      to="/"
      class="flex flex-col items-center justify-center w-16 py-1 rounded-xl text-xs font-medium transition"
      :class="$route.path === '/' ? 'text-amber-400 font-bold' : 'text-[var(--text-muted)] hover:text-amber-300'"
    >
      <span class="text-xl">🗺️</span>
      <span class="text-[10px] mt-0.5">Карта</span>
    </router-link>

    <router-link
      to="/dictionary"
      class="flex flex-col items-center justify-center w-16 py-1 rounded-xl text-xs font-medium transition relative"
      :class="$route.path === '/dictionary' ? 'text-amber-400 font-bold' : 'text-[var(--text-muted)] hover:text-amber-300'"
    >
      <span class="text-xl">📖</span>
      <span class="text-[10px] mt-0.5">Словарь</span>
      <span
        v-if="dictionaryCount > 0"
        class="absolute top-1 right-2 w-4 h-4 rounded-full bg-amber-500 text-amber-950 font-bold text-[9px] flex items-center justify-center shadow"
      >
        {{ dictionaryCount > 99 ? '99+' : dictionaryCount }}
      </span>
    </router-link>

    <router-link
      to="/achievements"
      class="flex flex-col items-center justify-center w-16 py-1 rounded-xl text-xs font-medium transition"
      :class="$route.path === '/achievements' ? 'text-amber-400 font-bold' : 'text-[var(--text-muted)] hover:text-amber-300'"
    >
      <span class="text-xl">🏆</span>
      <span class="text-[10px] mt-0.5">Награды</span>
    </router-link>

    <router-link
      v-if="authStore.isTeacher"
      to="/teacher"
      class="flex flex-col items-center justify-center w-16 py-1 rounded-xl text-xs font-medium transition"
      :class="$route.path === '/teacher' ? 'text-purple-400 font-bold' : 'text-[var(--text-muted)] hover:text-purple-300'"
    >
      <span class="text-xl">🧙‍♂️</span>
      <span class="text-[10px] mt-0.5">Студия</span>
    </router-link>

    <button
      v-else
      type="button"
      class="flex flex-col items-center justify-center w-16 py-1 rounded-xl text-xs font-medium text-[var(--text-muted)] hover:text-amber-300 transition"
      @click="$emit('open-profile')"
    >
      <span class="text-xl">{{ authStore.userAvatar }}</span>
      <span class="text-[10px] mt-0.5">Герой</span>
    </button>
  </nav>
</template>

<script setup>
import { useAuthStore } from '../../stores/auth'

defineProps({
  dictionaryCount: { type: Number, default: 0 }
})

defineEmits(['open-profile'])

const authStore = useAuthStore()
</script>
