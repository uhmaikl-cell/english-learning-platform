<template>
  <div>
    <!-- Затемнение фона (Backdrop) -->
    <Transition name="fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 bg-black/75 z-40 backdrop-blur-sm md:hidden"
        @click="closeDrawer"
      ></div>
    </Transition>

    <!-- Выдвижная панель (Mobile Drawer) -->
    <Transition name="drawer">
      <aside
        v-if="isOpen"
        class="fixed top-0 bottom-0 left-0 w-80 max-w-[85vw] z-50 bg-[var(--drawer-bg)] border-r border-amber-600/40 shadow-2xl flex flex-col md:hidden text-[var(--text-main)]"
      >
        <!-- Шапка панели -->
        <div class="p-5 border-b border-amber-600/30 flex items-center justify-between bg-black/20">
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-xl bg-amber-950/60 border border-amber-500/50 flex items-center justify-center text-xl shadow">
              🏰
            </div>
            <div>
              <h3 class="font-serif font-bold text-amber-400 leading-tight">
                EngTruck Guild
              </h3>
              <p class="text-[11px] text-[var(--text-muted)]">
                Мобильная застава
              </p>
            </div>
          </div>
          <button
            type="button"
            class="w-9 h-9 rounded-lg border border-amber-600/30 text-amber-400 hover:bg-amber-900/30 flex items-center justify-center transition"
            @click="closeDrawer"
          >
            ✕
          </button>
        </div>

        <!-- Профиль пользователя в меню -->
        <div class="p-4 border-b border-amber-600/20 bg-amber-950/10">
          <div class="flex items-center gap-3">
            <div class="w-12 h-12 rounded-2xl bg-amber-900/40 border border-amber-500/40 flex items-center justify-center text-2xl shadow-inner">
              {{ authStore.userAvatar }}
            </div>
            <div class="flex-1 min-w-0">
              <div class="font-bold text-sm truncate text-amber-200">
                {{ authStore.userDisplayName }}
              </div>
              <div class="text-xs text-[var(--text-muted)] truncate">
                {{ authStore.user?.email || 'Автономный режим' }}
              </div>
              <span
                class="inline-block mt-1 px-2 py-0.5 rounded-full text-[10px] font-semibold tracking-wider uppercase"
                :class="authStore.isTeacher ? 'bg-purple-900/60 text-purple-300 border border-purple-500/40' : 'bg-amber-900/60 text-amber-300 border border-amber-500/40'"
              >
                {{ authStore.isTeacher ? 'Наставник' : 'Студент' }}
              </span>
            </div>
          </div>

          <!-- Показатели учащегося -->
          <div class="grid grid-cols-3 gap-2 mt-4 text-center">
            <div class="p-2 rounded-xl bg-black/20 border border-amber-600/20">
              <div class="text-xs">❤️</div>
              <div class="text-xs font-bold text-red-400">{{ userStats.lives }} / 5</div>
              <div class="text-[9px] text-[var(--text-muted)]">Жизни</div>
            </div>
            <div class="p-2 rounded-xl bg-black/20 border border-amber-600/20">
              <div class="text-xs">⭐</div>
              <div class="text-xs font-bold text-amber-400">{{ userStats.xp }}</div>
              <div class="text-[9px] text-[var(--text-muted)]">Опыт XP</div>
            </div>
            <div class="p-2 rounded-xl bg-black/20 border border-amber-600/20">
              <div class="text-xs">🔥</div>
              <div class="text-xs font-bold text-orange-400">{{ userStats.streak_days }} дн.</div>
              <div class="text-[9px] text-[var(--text-muted)]">Ударный</div>
            </div>
          </div>
        </div>

        <!-- Навигационные ссылки (Vue Router) -->
        <nav class="flex-1 overflow-y-auto p-4 space-y-1.5">
          <router-link
            to="/"
            class="flex items-center gap-3.5 px-4 py-3 rounded-xl font-medium text-sm transition"
            :class="$route.path === '/' ? 'bg-amber-600/30 text-amber-300 border border-amber-500/40 shadow' : 'hover:bg-amber-900/20 text-zinc-300 hover:text-white'"
            @click="closeDrawer"
          >
            <span class="text-lg">🗺️</span>
            <span>Карта курсов (A1-C1)</span>
          </router-link>

          <router-link
            to="/dictionary"
            class="flex items-center gap-3.5 px-4 py-3 rounded-xl font-medium text-sm transition"
            :class="$route.path === '/dictionary' ? 'bg-amber-600/30 text-amber-300 border border-amber-500/40 shadow' : 'hover:bg-amber-900/20 text-zinc-300 hover:text-white'"
            @click="closeDrawer"
          >
            <span class="text-lg">📖</span>
            <div class="flex-1 flex justify-between items-center">
              <span>Личный словарь</span>
              <span class="text-xs px-2 py-0.5 rounded-full bg-amber-950/60 border border-amber-600/30 text-amber-400">
                {{ dictionaryCount }}
              </span>
            </div>
          </router-link>

          <router-link
            to="/achievements"
            class="flex items-center gap-3.5 px-4 py-3 rounded-xl font-medium text-sm transition"
            :class="$route.path === '/achievements' ? 'bg-amber-600/30 text-amber-300 border border-amber-500/40 shadow' : 'hover:bg-amber-900/20 text-zinc-300 hover:text-white'"
            @click="closeDrawer"
          >
            <span class="text-lg">🏆</span>
            <span>Книга достижений</span>
          </router-link>

          <router-link
            to="/profile"
            class="flex items-center gap-3.5 px-4 py-3 rounded-xl font-medium text-sm transition"
            :class="$route.path === '/profile' ? 'bg-amber-600/30 text-amber-300 border border-amber-500/40 shadow' : 'hover:bg-amber-900/20 text-zinc-300 hover:text-white'"
            @click="closeDrawer"
          >
            <span class="text-lg">👤</span>
            <span>Личный кабинет</span>
          </router-link>

          <!-- Ссылка для учителей (RBAC) -->
          <router-link
            v-if="authStore.isTeacher"
            to="/teacher"
            class="flex items-center gap-3.5 px-4 py-3 rounded-xl font-medium text-sm transition text-purple-300 border border-purple-600/30 hover:bg-purple-950/30"
            :class="$route.path === '/teacher' ? 'bg-purple-900/40 border-purple-500 text-purple-200 shadow' : ''"
            @click="closeDrawer"
          >
            <span class="text-lg">🧙‍♂️</span>
            <span>Мастерская уроков (RBAC)</span>
          </router-link>
        </nav>

        <!-- Подвал Drawer (Тема и Выход) -->
        <div class="p-4 border-t border-amber-600/30 bg-black/20 space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-xs text-[var(--text-muted)] font-medium">Оформление свитка</span>
            <ThemeToggle />
          </div>

          <button
            type="button"
            class="w-full py-2.5 px-3 rounded-xl border border-red-500/40 bg-red-950/20 text-red-300 hover:bg-red-950/40 text-xs font-bold transition flex items-center justify-center gap-2"
            @click="handleLogout"
          >
            <span>🚪</span>
            <span>Покинуть Гильдию</span>
          </button>
        </div>
      </aside>
    </Transition>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import ThemeToggle from '../common/ThemeToggle.vue'

const props = defineProps({
  isOpen: { type: Boolean, default: false },
  userStats: {
    type: Object,
    default: () => ({ lives: 5, xp: 0, streak_days: 0 })
  },
  dictionaryCount: { type: Number, default: 0 }
})

const emit = defineEmits(['close'])
const router = useRouter()
const authStore = useAuthStore()

function closeDrawer() {
  emit('close')
}

function handleLogout() {
  authStore.logout()
  closeDrawer()
  router.push('/login')
}
</script>
