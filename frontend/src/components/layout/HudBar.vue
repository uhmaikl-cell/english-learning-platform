<template>
  <header
    class="hud-bar fixed top-4 inset-x-0 z-50 pointer-events-none mx-auto flex w-[95%] max-w-4xl items-center justify-between px-3"
  >
    <!-- Левая плашка: Уровень и Профиль -->
    <div
      class="pointer-events-auto flex items-center gap-2.5 rounded-2xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.95)_100%)] px-3.5 py-2 shadow-[0_8px_24px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.08)] backdrop-blur-md transition-all duration-300 hover:border-amber-400/60"
    >
      <div
        class="flex h-9 w-9 items-center justify-center rounded-xl border border-amber-400/50 bg-[radial-gradient(circle,#78350f_0%,#1c120c_100%)] text-lg shadow-[0_0_12px_rgba(245,158,11,0.3)]"
        aria-hidden="true"
      >
        🧙‍♂️
      </div>
      <div class="hidden sm:block">
        <p class="font-['Cinzel',serif] text-[10px] font-black uppercase tracking-wider text-amber-300/80">
          {{ userRoleLabel }}
        </p>
        <p class="font-['Cinzel',serif] text-xs font-black text-amber-100 truncate max-w-[110px]">
          {{ userName }}
        </p>
      </div>
    </div>

    <!-- Центральная/Правая группа: Жизни (Сердечки), Опыт (XP) и Серия (Streak) -->
    <div class="pointer-events-auto flex items-center gap-2 sm:gap-3">
      <!-- 1. Счетчик ЖИЗНЕЙ (Сердечки) с микроанимацией и кликом для покупки -->
      <button
        type="button"
        class="group relative flex items-center gap-1.5 rounded-2xl border px-3 py-2 shadow-[0_8px_24px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.08)] backdrop-blur-md transition-all duration-300 active:scale-95"
        :class="[
          lives <= 1
            ? 'border-red-500/70 bg-red-950/60 text-red-200 animate-pulse shadow-[0_0_20px_rgba(239,68,68,0.35)]'
            : 'border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.95)_100%)] text-amber-100 hover:border-amber-400/60'
        ]"
        title="Пул жизней. Нажмите для пополнения"
        @click="$emit('open-refill')"
      >
        <span
          class="heart-icon inline-block text-base transition-transform duration-300 group-hover:scale-125"
          :class="{ 'animate-heart-shake': livesLostTrigger }"
          aria-hidden="true"
        >
          ❤️
        </span>
        <span class="font-['Cinzel',serif] text-xs sm:text-sm font-black tabular-nums">
          {{ lives }}/{{ maxLives }}
        </span>
        <span
          v-if="lives < maxLives"
          class="ml-0.5 flex h-4 w-4 items-center justify-center rounded-full bg-amber-500/20 text-[10px] font-bold text-amber-300 hover:bg-amber-500/40"
        >
          +
        </span>
      </button>

      <!-- 2. Счетчик ОПЫТА (XP) с анимацией прироста -->
      <div
        class="relative flex items-center gap-1.5 rounded-2xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.95)_100%)] px-3 py-2 shadow-[0_8px_24px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.08)] backdrop-blur-md transition-all duration-300 hover:border-amber-400/60"
        :class="{ 'border-amber-400 shadow-[0_0_25px_rgba(245,158,11,0.4)]': xpGainTrigger }"
      >
        <span class="text-base" aria-hidden="true">💎</span>
        <span class="font-['Cinzel',serif] text-xs sm:text-sm font-black tabular-nums text-amber-300">
          {{ displayXp }} XP
        </span>
      </div>

      <!-- 3. Счетчик СЕРИИ ДНЕЙ (Daily Streak) -->
      <div
        class="flex items-center gap-1.5 rounded-2xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.95)_100%)] px-3 py-2 shadow-[0_8px_24px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.08)] backdrop-blur-md transition-all duration-300 hover:border-amber-400/60"
        :class="streak > 0 ? 'text-orange-400' : 'text-amber-200/50'"
        :title="`Текущая серия непрерывных занятий: ${streak} дн.`"
      >
        <span class="text-base" :class="{ 'animate-bounce': streak > 0 }" aria-hidden="true">🔥</span>
        <span class="font-['Cinzel',serif] text-xs sm:text-sm font-black tabular-nums">
          {{ streak }}
        </span>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { usePlayerStore } from '../../stores/player'
import { useAuthStore } from '../../stores/auth'

const props = defineProps({
  maxLives: { type: Number, default: 5 }
})

defineEmits(['open-refill'])

const playerStore = usePlayerStore()
const authStore = useAuthStore()

const lives = computed(() => playerStore.lives ?? 5)
const xp = computed(() => playerStore.xp ?? 0)
const streak = computed(() => playerStore.streakDays ?? 0)

const userName = computed(() => authStore.user?.email?.split('@')[0] || 'Герой')
const userRoleLabel = computed(() => {
  const role = authStore.user?.role || 'student'
  if (role === 'teacher') return 'Наставник'
  if (role === 'admin') return 'Магистр'
  return 'Странник'
})

// Анимационные триггеры
const livesLostTrigger = ref(false)
const xpGainTrigger = ref(false)
const displayXp = ref(xp.value)

// Отслеживание потери сердечка (анимация тряски)
watch(lives, (newVal, oldVal) => {
  if (oldVal !== undefined && newVal < oldVal) {
    livesLostTrigger.value = true
    setTimeout(() => {
      livesLostTrigger.value = false
    }, 600)
  }
})

// Плавная анимация прироста XP
watch(xp, (newVal, oldVal) => {
  if (oldVal !== undefined && newVal > oldVal) {
    xpGainTrigger.value = true
    const diff = newVal - oldVal
    const step = Math.max(1, Math.floor(diff / 15))
    let current = oldVal
    const timer = setInterval(() => {
      current += step
      if (current >= newVal) {
        displayXp.value = newVal
        clearInterval(timer)
      } else {
        displayXp.value = current
      }
    }, 25)
    setTimeout(() => {
      xpGainTrigger.value = false
    }, 1000)
  } else {
    displayXp.value = newVal
  }
}, { immediate: true })
</script>

<style scoped>
@keyframes heartShake {
  0%, 100% { transform: scale(1); }
  20%, 60% { transform: scale(1.3) rotate(-12deg); }
  40%, 80% { transform: scale(1.3) rotate(12deg); }
}

.animate-heart-shake {
  animation: heartShake 0.6s ease-in-out;
}
</style>
