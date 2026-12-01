<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\english-platform\frontend\src\components\tavern\TavernTopBar.vue -->
  <header class="tavern-topbar pointer-events-none fixed inset-x-0 top-0 z-50">
    <!-- Мягкий затемняющий градиент вместо плотной шапки -->
    <div class="tavern-topbar-scrim absolute inset-x-0 top-0 h-28"></div>

    <div class="relative mx-auto flex w-full max-w-7xl items-center justify-between gap-3 px-3 py-2.5 sm:px-6 sm:py-3.5">
      <!-- Логотип -->
      <router-link
        to="/"
        class="pointer-events-auto group flex min-w-0 items-center gap-2.5 rounded-2xl px-1 py-1 focus:outline-none focus-visible:ring-2 focus-visible:ring-amber-300/70"
        aria-label="EngTruck — на главную"
      >
        <span class="logo-emblem relative flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-amber-300/45 text-lg sm:h-11 sm:w-11 sm:text-xl">
          <span class="absolute inset-0 rounded-xl bg-[radial-gradient(circle_at_35%_25%,#fcd34d,#b45309_72%,#451a03)] opacity-90"></span>
          <span class="relative drop-shadow-[0_2px_3px_rgba(0,0,0,.65)]">⚔️</span>
        </span>

        <span class="min-w-0 leading-none">
          <span class="block truncate font-['Cinzel',serif] text-[15px] font-black tracking-[0.08em] text-amber-100 drop-shadow-[0_2px_6px_rgba(0,0,0,.9)] sm:text-lg">
            EngTruck
          </span>
          <span class="mt-1 block truncate text-[8px] font-bold uppercase tracking-[0.28em] text-amber-300/70 sm:text-[9px]">
            Guild of English
          </span>
        </span>
      </router-link>

      <!-- Правый блок: Кнопка меню преподавателя (RBAC) + Аккаунт -->
      <div class="pointer-events-auto flex items-center gap-2 sm:gap-3">
        <button
          v-if="authStore.isTeacher"
          type="button"
          class="flex items-center gap-1.5 rounded-full border border-purple-400/55 bg-purple-950/75 px-3 py-1.5 text-[11px] font-black text-purple-200 shadow-[0_0_18px_rgba(168,85,247,0.35)] backdrop-blur-md transition hover:border-purple-300 hover:bg-purple-900/80 active:scale-95 sm:px-3.5 sm:text-xs"
          @click="teacherDrawerOpen = true"
        >
          <span>🧙‍♂️</span>
          <span class="hidden min-[440px]:inline">Меню наставника</span>
        </button>

      <!-- Аккаунт -->
      <div ref="accountRef" class="relative">
        <button
          type="button"
          class="account-pill group flex max-w-[190px] items-center gap-2 rounded-full border border-amber-500/30 bg-black/45 py-1 pl-1 pr-2.5 backdrop-blur-md transition hover:border-amber-300/60 hover:bg-black/60 active:scale-[0.98] sm:max-w-none sm:gap-2.5 sm:pr-3"
          :aria-expanded="menuOpen"
          aria-haspopup="menu"
          @click.stop="toggleMenu"
        >
          <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-amber-400/45 bg-[radial-gradient(circle_at_35%_30%,#78350f,#1c0f06)] text-base shadow-[inset_0_1px_0_rgba(255,255,255,.15)] sm:h-9 sm:w-9">
            {{ authStore.user?.role === 'teacher' ? '🧙‍♂️' : '⚔️' }}
          </span>
          <span class="min-w-0 text-left">
            <span class="block truncate text-[11px] font-black leading-tight text-amber-100 sm:text-xs">
              {{ authStore.userDisplayName }}
            </span>
            <span class="hidden text-[8px] font-bold uppercase tracking-[0.18em] text-amber-300/55 sm:block">
              {{ authStore.isTeacher ? 'Наставник' : 'Странник' }}
            </span>
          </span>
          <span class="ml-0.5 text-[9px] text-amber-300/60 transition-transform duration-200" :class="{ 'rotate-180': menuOpen }">▼</span>
        </button>

        <Transition name="account-pop">
          <div
            v-if="menuOpen"
            class="absolute right-0 top-full mt-2 w-64 overflow-hidden rounded-2xl border border-amber-600/45 bg-[linear-gradient(180deg,rgba(38,23,12,.98),rgba(14,8,4,.99))] p-2 text-amber-50 shadow-[0_24px_60px_rgba(0,0,0,.85),0_0_30px_-12px_rgba(245,158,11,.45)] backdrop-blur-md"
            role="menu"
          >
            <div class="mb-1.5 rounded-xl border border-amber-800/40 bg-black/25 px-3 py-2">
              <p class="truncate text-xs font-black text-amber-100">{{ authStore.userDisplayName }}</p>
              <p class="mt-0.5 truncate text-[10px] text-amber-200/45">{{ authStore.user?.email || 'Автономный режим' }}</p>
              <div class="mt-2 flex items-center gap-2 text-[10px] font-bold">
                <span class="rounded-full border border-red-500/25 bg-red-950/40 px-2 py-0.5 text-red-300">❤ {{ playerStore.lives }}</span>
                <span class="rounded-full border border-amber-500/25 bg-amber-950/40 px-2 py-0.5 text-amber-300">★ {{ playerStore.xp }}</span>
                <span class="rounded-full border border-orange-500/25 bg-orange-950/40 px-2 py-0.5 text-orange-300">🔥 {{ playerStore.streakDays }}</span>
              </div>
            </div>

            <router-link
              v-for="item in menuLinks"
              :key="item.to"
              :to="item.to"
              class="flex items-center gap-2.5 rounded-lg px-3 py-2 text-[11px] font-semibold text-amber-100/80 transition hover:bg-amber-900/35 hover:text-amber-100"
              role="menuitem"
              @click="menuOpen = false"
            >
              <span class="text-sm">{{ item.icon }}</span>
              <span>{{ item.label }}</span>
            </router-link>

            <div class="my-1.5 h-px bg-amber-700/25"></div>

            <div class="flex items-center justify-between rounded-lg px-3 py-1.5">
              <span class="text-[10px] font-semibold uppercase tracking-wider text-amber-200/40">Свет / тьма</span>
              <ThemeToggle />
            </div>

            <button
              type="button"
              class="mt-1 flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-left text-[11px] font-bold text-red-300/90 transition hover:bg-red-950/40 hover:text-red-200"
              role="menuitem"
              @click="handleLogout"
            >
              <span class="text-sm">🚪</span>
              <span>Выйти из аккаунта</span>
            </button>
          </div>
        </Transition>
      </div>
      </div>
    </div>

    <TeacherQuickDrawer :open="teacherDrawerOpen" @close="teacherDrawerOpen = false" />
  </header>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { usePlayerStore } from '../../stores/player'
import { useUiStore } from '../../stores/ui'
import ThemeToggle from '../common/ThemeToggle.vue'
import TeacherQuickDrawer from '../teacher/TeacherQuickDrawer.vue'

const router = useRouter()
const authStore = useAuthStore()
const playerStore = usePlayerStore()
const uiStore = useUiStore()

const accountRef = ref(null)
const menuOpen = ref(false)
const teacherDrawerOpen = ref(false)

const menuLinks = computed(() => {
  const links = [
    { to: '/dictionary', icon: '📖', label: 'Личный словарь' },
    { to: '/achievements', icon: '🏆', label: 'Книга достижений' }
  ]
  if (authStore.isTeacher) {
    links.push({ to: '/teacher', icon: '🧙‍♂️', label: 'Мастерская наставника' })
  }
  return links
})

function toggleMenu() {
  menuOpen.value = !menuOpen.value
}

function closeOnOutside(event) {
  if (!accountRef.value?.contains(event.target)) menuOpen.value = false
}

function closeOnEscape(event) {
  if (event.key === 'Escape') menuOpen.value = false
}

function handleLogout() {
  menuOpen.value = false
  authStore.logout()
  playerStore.logout()
  uiStore.closeDrawer()
  router.push('/login')
}

onMounted(() => {
  document.addEventListener('click', closeOnOutside)
  document.addEventListener('keydown', closeOnEscape)
})

onUnmounted(() => {
  document.removeEventListener('click', closeOnOutside)
  document.removeEventListener('keydown', closeOnEscape)
})
</script>

<style scoped>
.tavern-topbar-scrim {
  background:
    linear-gradient(180deg, rgba(4, 2, 1, 0.92) 0%, rgba(6, 3, 1, 0.55) 45%, transparent 100%);
  pointer-events: none;
}

.logo-emblem {
  box-shadow:
    0 8px 18px rgba(0, 0, 0, 0.75),
    inset 0 1px 0 rgba(255, 255, 255, 0.45),
    0 0 18px -4px rgba(245, 158, 11, 0.55);
}

.account-pop-enter-active,
.account-pop-leave-active {
  transition: opacity 0.18s ease, transform 0.18s cubic-bezier(0.16, 1, 0.3, 1);
}

.account-pop-enter-from,
.account-pop-leave-to {
  opacity: 0;
  transform: translateY(-6px) scale(0.98);
}

@media (prefers-reduced-motion: reduce) {
  .account-pop-enter-active,
  .account-pop-leave-active {
    transition: none;
  }
}
</style>
