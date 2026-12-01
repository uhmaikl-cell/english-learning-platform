<template>
  <header class="tavern-header app-header sticky top-0 z-30 w-full border-b border-amber-600/30 bg-[var(--bg-navbar)] backdrop-blur-md shadow-md transition-colors duration-300">
    <div class="max-w-7xl mx-auto px-3 sm:px-6 h-16 flex items-center justify-between gap-2 sm:gap-4">
      <!-- Левая часть: Гамбургер (mobile) + Логотип -->
      <div class="flex items-center gap-3">
        <!-- Кнопка открытия мобильного Drawer (md:hidden) -->
        <button
          type="button"
          class="md:hidden flex items-center justify-center w-10 h-10 rounded-xl border border-amber-600/40 bg-amber-950/30 text-amber-300 hover:bg-amber-900/40 transition active:scale-95"
          aria-label="Открыть меню"
          @click="$emit('toggle-drawer')"
        >
          <span class="text-xl leading-none">☰</span>
        </button>

        <!-- Бренд-логотип с переходом на главную -->
        <router-link
          to="/"
          class="flex items-center gap-2.5 group focus:outline-none"
        >
          <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-600 via-amber-700 to-amber-950 border border-amber-400/50 flex items-center justify-center text-xl shadow-md group-hover:scale-105 transition-transform duration-200">
            ⚔️
          </div>
          <div class="hidden sm:block">
            <span class="block font-serif font-black tracking-wide text-base sm:text-lg text-amber-500 dark:text-amber-400 leading-tight">
              EngTruck
            </span>
            <span class="block text-[10px] tracking-wider uppercase text-[var(--text-muted)] font-semibold -mt-0.5">
              Guild of English
            </span>
          </div>
        </router-link>

        <!-- Десктопная навигация (md:flex) -->
        <nav class="hidden md:flex items-center gap-1.5 ml-4 lg:ml-8">
          <router-link
            to="/"
            class="px-3 py-1.5 rounded-lg text-xs lg:text-sm font-medium transition flex items-center gap-1.5"
            :class="$route.path === '/' ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' : 'text-[var(--text-muted)] hover:text-amber-400 hover:bg-amber-950/20'"
          >
            <span>🗺️</span>
            <span>Карта</span>
          </router-link>

          <router-link
            to="/dictionary"
            class="px-3 py-1.5 rounded-lg text-xs lg:text-sm font-medium transition flex items-center gap-1.5"
            :class="$route.path === '/dictionary' ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' : 'text-[var(--text-muted)] hover:text-amber-400 hover:bg-amber-950/20'"
          >
            <span>📖</span>
            <span>Словарь</span>
            <span v-if="dictionaryCount > 0" class="px-1.5 py-0.2 rounded-full text-[10px] bg-amber-950/60 text-amber-300 border border-amber-600/30">
              {{ dictionaryCount }}
            </span>
          </router-link>

          <router-link
            to="/achievements"
            class="px-3 py-1.5 rounded-lg text-xs lg:text-sm font-medium transition flex items-center gap-1.5"
            :class="$route.path === '/achievements' ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' : 'text-[var(--text-muted)] hover:text-amber-400 hover:bg-amber-950/20'"
          >
            <span>🏆</span>
            <span>Награды</span>
          </router-link>

          <router-link
            to="/profile"
            class="px-3 py-1.5 rounded-lg text-xs lg:text-sm font-medium transition flex items-center gap-1.5"
            :class="$route.path === '/profile' ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' : 'text-[var(--text-muted)] hover:text-amber-400 hover:bg-amber-950/20'"
          >
            <span>👤</span>
            <span>Профиль</span>
          </router-link>

          <button
            v-if="authStore.isTeacher"
            type="button"
            class="px-3 py-1.5 rounded-lg text-xs lg:text-sm font-bold transition flex items-center gap-1.5 text-purple-300 border border-purple-500/45 bg-purple-950/40 hover:bg-purple-900/50"
            @click="teacherDrawerOpen = true"
          >
            <span>🧙‍♂️</span>
            <span>Меню наставника</span>
          </button>
        </nav>
      </div>

      <!-- Правая часть: Игровые показатели (HUD) + Тема + Профиль -->
      <div class="flex items-center gap-2 sm:gap-3">
        <!-- Бэйдж жизней (Hearts) -->
        <div
          class="flex items-center gap-1 px-2.5 py-1 rounded-xl bg-red-950/30 border border-red-500/30 text-red-400 font-bold text-xs sm:text-sm shadow-sm"
          :class="{ 'animate-pulse': lives <= 1 }"
          title="Запас жизней"
        >
          <span class="text-sm">❤️</span>
          <span>{{ lives }}</span>
        </div>

        <!-- Бэйдж опыта (XP) -->
        <div
          class="flex items-center gap-1 px-2.5 py-1 rounded-xl bg-amber-950/30 border border-amber-500/30 text-amber-400 font-bold text-xs sm:text-sm shadow-sm"
          title="Очки опыта"
        >
          <span class="text-sm">⭐</span>
          <span>{{ xp }}</span>
          <span class="hidden sm:inline text-[10px] text-amber-500/70 font-semibold">XP</span>
        </div>

        <!-- Бэйдж ударного режима (Streak) -->
        <div
          class="flex items-center gap-1 px-2.5 py-1 rounded-xl bg-orange-950/30 border border-orange-500/30 text-orange-400 font-bold text-xs sm:text-sm shadow-sm"
          title="Серия непрерывных дней"
        >
          <span class="text-sm">🔥</span>
          <span>{{ streakDays }}</span>
        </div>

        <!-- Кнопка переключения светлой/темной темы -->
        <ThemeToggle />

        <!-- Профиль пользователя или кнопка входа -->
        <div v-if="authStore.isAuthenticated" class="relative group">
          <button
            type="button"
            class="flex items-center gap-2 p-1 sm:px-2.5 sm:py-1 rounded-xl border border-amber-600/30 bg-black/20 hover:bg-amber-950/30 transition text-left focus:outline-none"
          >
            <span class="w-8 h-8 rounded-lg bg-amber-900/40 border border-amber-500/40 flex items-center justify-center text-base shadow">
              {{ authStore.userAvatar }}
            </span>
            <span class="hidden lg:block text-xs font-semibold text-amber-200 max-w-[100px] truncate">
              {{ authStore.userDisplayName }}
            </span>
          </button>

          <!-- Выпадающее меню профиля (Desktop) -->
          <div class="hidden group-hover:block absolute right-0 top-full mt-1 w-48 p-2 rounded-xl bg-[var(--bg-surface-elevated)] border border-amber-600/40 shadow-xl z-50 text-xs">
            <div class="px-2 py-1.5 border-b border-amber-600/20 mb-1">
              <div class="font-bold text-amber-300 truncate">{{ authStore.userDisplayName }}</div>
              <div class="text-[10px] text-[var(--text-muted)] truncate">{{ authStore.user?.email }}</div>
            </div>
            <button
              type="button"
              class="w-full text-left px-2 py-1.5 rounded-lg text-red-400 hover:bg-red-950/30 transition flex items-center gap-2"
              @click="handleLogout"
            >
              <span>🚪</span>
              <span>Выйти из аккаунта</span>
            </button>
          </div>
        </div>

        <router-link
          v-else
          to="/login"
          class="px-3.5 py-1.5 rounded-xl font-bold text-xs bg-amber-500 hover:bg-amber-400 text-amber-950 shadow transition active:scale-95"
        >
          Войти
        </router-link>
      </div>
    </div>
    <TeacherQuickDrawer :open="teacherDrawerOpen" @close="teacherDrawerOpen = false" />
  </header>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import ThemeToggle from '../common/ThemeToggle.vue'
import TeacherQuickDrawer from '../teacher/TeacherQuickDrawer.vue'

defineProps({
  lives: { type: Number, default: 5 },
  xp: { type: Number, default: 0 },
  streakDays: { type: Number, default: 0 },
  dictionaryCount: { type: Number, default: 0 }
})

defineEmits(['toggle-drawer'])

const router = useRouter()
const authStore = useAuthStore()
const teacherDrawerOpen = ref(false)

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.tavern-header {
  background-image:
    linear-gradient(180deg, rgba(28, 16, 8, 0.6) 0%, rgba(10, 6, 3, 0.25) 100%),
    repeating-linear-gradient(
      90deg,
      rgba(0, 0, 0, 0.14) 0px,
      rgba(0, 0, 0, 0.14) 1px,
      transparent 1px,
      transparent 52px
    );
  box-shadow:
    0 10px 30px -16px rgba(0, 0, 0, 0.9),
    inset 0 -1px 0 rgba(245, 158, 11, 0.12);
}

:root[data-theme='light'] .tavern-header {
  background-image: linear-gradient(180deg, rgba(255, 252, 245, 0.75), rgba(246, 236, 216, 0.4));
}
</style>
