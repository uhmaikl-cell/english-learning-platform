<template>
  <div class="lesson-summary-view mx-auto w-full max-w-4xl px-4 py-8 sm:px-6">
    <!-- Главная триумфальная карточка (~50% высоты экрана) -->
    <section
      class="summary-hero relative flex min-h-[46vh] sm:min-h-[50vh] flex-col justify-between overflow-hidden rounded-3xl border border-amber-500/50 bg-[linear-gradient(180deg,rgba(38,23,12,0.96)_0%,rgba(20,12,6,0.98)_60%,rgba(10,6,3,0.99)_100%)] p-6 sm:p-10 text-center shadow-[0_24px_70px_rgba(0,0,0,0.9),0_0_45px_rgba(245,158,11,0.25),inset_0_1px_0_rgba(255,255,255,0.08)] transition-all duration-300"
    >
      <!-- Декоративные лучи победы -->
      <div class="pointer-events-none absolute -top-20 left-1/2 -translate-x-1/2 h-72 w-72 rounded-full bg-amber-500/20 blur-3xl" aria-hidden="true"></div>

      <!-- Верхняя часть: Лавры и Заголовок -->
      <div class="relative z-10">
        <div class="mx-auto mb-4 flex h-20 w-20 items-center justify-center rounded-3xl border border-amber-400/60 bg-[radial-gradient(circle,#b45309_0%,#1c120c_100%)] text-4xl shadow-[0_0_30px_rgba(245,158,11,0.5)] animate-bounce">
          🏆
        </div>
        <p class="font-['Cinzel',serif] text-xs font-black uppercase tracking-[0.25em] text-amber-400/80">
          Учебная карта пройдена
        </p>
        <h1 class="mt-1 font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-amber-100 drop-shadow">
          {{ lesson?.title || 'Испытание завершено!' }}
        </h1>
        <p class="mt-1 text-xs text-amber-200/60">
          Уровень {{ lesson?.level || 'A1' }} · Все вопросы успешно закрыты
        </p>
      </div>

      <!-- Средняя часть: Сетка крупных карточек аналитики (~50% экрана) -->
      <div class="relative z-10 my-6 grid grid-cols-1 sm:grid-cols-3 gap-4">
        <!-- 1. Карточка заработанного XP -->
        <div class="flex flex-col items-center justify-center rounded-2xl border border-amber-500/40 bg-black/40 p-5 shadow-inner transition hover:border-amber-400 hover:scale-[1.02]">
          <span class="text-3xl mb-1" aria-hidden="true">💎</span>
          <p class="font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-amber-300 tabular-nums">
            +{{ earnedXp }} XP
          </p>
          <span class="mt-1 text-[11px] font-bold text-amber-200/70">Начислено опыта</span>
          <!-- Статус антифарминга 0.5x при повторном прохождении -->
          <span
            v-if="isRepeated"
            class="mt-2 rounded-full border border-amber-400/30 bg-amber-500/15 px-2.5 py-0.5 text-[9px] font-bold text-amber-300"
            title="Защита от фарминга: повторное прохождение приносит 0.5x опыта"
          >
            🛡️ 0.5× Повтор темы
          </span>
        </div>

        <!-- 2. Карточка точности (%) -->
        <div class="flex flex-col items-center justify-center rounded-2xl border border-emerald-500/40 bg-black/40 p-5 shadow-inner transition hover:border-emerald-400 hover:scale-[1.02]">
          <span class="text-3xl mb-1" aria-hidden="true">🎯</span>
          <p class="font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-emerald-300 tabular-nums">
            {{ accuracyPercent }}%
          </p>
          <span class="mt-1 text-[11px] font-bold text-emerald-200/70">Точность ответов</span>
          <span class="mt-2 text-[10px] text-amber-200/50">
            {{ errorsCount === 0 ? 'Без единой ошибки!' : `Ошибок: ${errorsCount}` }}
          </span>
        </div>

        <!-- 3. Карточка серии дней (Daily Streak) -->
        <div class="flex flex-col items-center justify-center rounded-2xl border border-orange-500/40 bg-black/40 p-5 shadow-inner transition hover:border-orange-400 hover:scale-[1.02]">
          <span class="text-3xl mb-1" aria-hidden="true">🔥</span>
          <p class="font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-orange-400 tabular-nums">
            {{ streakDays }} дн.
          </p>
          <span class="mt-1 text-[11px] font-bold text-orange-200/70">Серия активности</span>
          <span class="mt-2 text-[10px] text-orange-300/60">Огонь не угасает!</span>
        </div>
      </div>

      <!-- Секция открытых достижений (если есть) -->
      <div
        v-if="unlockedAchievements.length"
        class="relative z-10 mb-6 rounded-2xl border border-amber-400/50 bg-amber-950/40 p-4 text-left backdrop-blur-sm"
      >
        <div class="flex items-center gap-2 mb-2">
          <span class="text-lg">🎖️</span>
          <h4 class="font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-300">
            Новые достижения разблокированы!
          </h4>
        </div>
        <div class="space-y-1.5">
          <div
            v-for="ach in unlockedAchievements"
            :key="ach.id"
            class="flex items-center justify-between text-xs text-amber-100"
          >
            <span class="font-bold">✦ {{ ach.title }}</span>
            <span class="text-[10px] text-amber-300/80">{{ ach.description }}</span>
          </div>
        </div>
      </div>

      <!-- Нижняя панель действий -->
      <div class="relative z-10 flex flex-col sm:flex-row items-center justify-center gap-3">
        <button
          type="button"
          class="flex min-h-[50px] w-full sm:w-auto min-w-[220px] items-center justify-center gap-2 rounded-2xl border border-amber-400 bg-gradient-to-r from-amber-600 via-amber-500 to-amber-600 px-6 py-3.5 font-['Cinzel',serif] text-xs sm:text-sm font-black uppercase tracking-wider text-amber-950 shadow-[0_0_25px_rgba(245,158,11,0.4)] transition-all duration-300 hover:brightness-110 active:scale-95"
          @click="$emit('continue')"
        >
          <span>К дорожке уроков</span>
          <span aria-hidden="true">➔</span>
        </button>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  summary: {
    type: Object,
    default: () => ({})
  },
  lesson: {
    type: Object,
    default: () => ({})
  }
})

defineEmits(['continue'])

const earnedXp = computed(() => Number(props.summary?.earned_xp ?? 15))
const errorsCount = computed(() => Number(props.summary?.errors_count ?? 0))
const totalQuestions = computed(() => Number(props.summary?.total_questions ?? 5))
const isRepeated = computed(() => Boolean(props.summary?.is_repeated))
const streakDays = computed(() => Number(props.summary?.streak_days ?? 3))
const unlockedAchievements = computed(() => props.summary?.unlocked_achievements || [])

const accuracyPercent = computed(() => {
  if (totalQuestions.value <= 0) return 100
  const correct = Math.max(0, totalQuestions.value - errorsCount.value)
  return Math.round((correct / totalQuestions.value) * 100)
})
</script>

<style scoped>
.summary-hero {
  backdrop-filter: blur(8px);
}
</style>
