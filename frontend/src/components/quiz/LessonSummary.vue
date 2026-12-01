<template>
  <div class="lesson-summary-view mx-auto w-full max-w-3xl px-4 py-8 sm:px-6">
    <section
      class="summary-hero relative flex min-h-[48vh] flex-col justify-between overflow-hidden rounded-3xl border border-amber-500/50 bg-[linear-gradient(180deg,rgba(38,23,12,0.96)_0%,rgba(20,12,6,0.98)_60%,rgba(10,6,3,0.99)_100%)] p-6 sm:p-10 text-center shadow-[0_24px_70px_rgba(0,0,0,0.9),0_0_45px_rgba(245,158,11,0.25),inset_0_1px_0_rgba(255,255,255,0.08)]"
    >
      <div class="pointer-events-none absolute -top-20 left-1/2 -translate-x-1/2 h-72 w-72 rounded-full bg-amber-500/20 blur-3xl" aria-hidden="true"></div>

      <div class="relative z-10">
        <div class="mx-auto mb-4 flex h-20 w-20 items-center justify-center rounded-3xl border border-amber-400/60 bg-[radial-gradient(circle,#b45309_0%,#1c120c_100%)] text-4xl shadow-[0_0_30px_rgba(245,158,11,0.5)]">
          🏆
        </div>
        <p class="font-['Cinzel',serif] text-xs font-black uppercase tracking-[0.25em] text-amber-400/80">
          {{ isPreview ? 'Режим предпросмотра завершён' : isRepeated ? 'Урок пройден повторно' : 'Испытание завершено!' }}
        </p>
        <h1 class="mt-1 font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-amber-100 drop-shadow">
          {{ lesson?.title || 'Учебная карта пройдена!' }}
        </h1>
        <p class="mt-1 text-xs text-amber-200/60">
          Уровень {{ lesson?.level || 'A1' }} · Опыт и статистика зафиксированы
        </p>
      </div>

      <!-- Детализация расчёта XP -->
      <div class="relative z-10 mt-5 rounded-2xl border border-amber-800/50 bg-black/35 p-4 text-left shadow-inner">
        <div class="flex items-center justify-between text-xs font-semibold">
          <span class="text-amber-100/65">⚜ Базовый опыт урока</span>
          <span class="font-black text-amber-300">+{{ baseXp }} XP</span>
        </div>
        <div class="mt-2 flex items-center justify-between text-xs font-semibold">
          <span class="text-amber-100/65">💔 Штраф за ошибки ({{ errorsCount }})</span>
          <span class="font-black" :class="penaltyXp > 0 ? 'text-red-400' : 'text-emerald-400'">
            {{ penaltyXp > 0 ? '−' + penaltyXp : '0' }} XP
          </span>
        </div>
        <div v-if="isRepeated" class="mt-2 flex items-center justify-between text-xs font-semibold">
          <span class="text-amber-100/65">🛡️ Анти-фарминг множитель</span>
          <span class="font-black text-orange-300">0.5×</span>
        </div>
        <div class="my-3 h-px bg-gradient-to-r from-transparent via-amber-700/50 to-transparent"></div>
        <div class="flex items-center justify-between">
          <span class="font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-200/75">Итоговый опыт</span>
          <span class="font-['Cinzel',serif] text-xl font-black text-amber-200">+{{ earnedXp }} XP</span>
        </div>
      </div>

      <!-- 3 карточки метрик -->
      <div class="relative z-10 my-5 grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div class="flex flex-col items-center justify-center rounded-2xl border border-amber-500/40 bg-black/40 p-4">
          <span class="text-2xl mb-1" aria-hidden="true">💎</span>
          <p class="font-['Cinzel',serif] text-2xl font-black text-amber-300 tabular-nums">{{ totalXp }}</p>
          <span class="mt-0.5 text-[11px] font-bold text-amber-200/70">Всего XP</span>
        </div>

        <div class="flex flex-col items-center justify-center rounded-2xl border border-emerald-500/40 bg-black/40 p-4">
          <span class="text-2xl mb-1" aria-hidden="true">🎯</span>
          <p class="font-['Cinzel',serif] text-2xl font-black text-emerald-300 tabular-nums">{{ accuracyPercent }}%</p>
          <span class="mt-0.5 text-[11px] font-bold text-emerald-200/70">Точность</span>
        </div>

        <div class="flex flex-col items-center justify-center rounded-2xl border border-orange-500/40 bg-black/40 p-4">
          <span class="text-2xl mb-1" aria-hidden="true">🔥</span>
          <p class="font-['Cinzel',serif] text-2xl font-black text-orange-400 tabular-nums">{{ streakDays }} дн.</p>
          <span class="mt-0.5 text-[11px] font-bold text-orange-200/70">Серия</span>
        </div>
      </div>

      <div
        v-if="achievementsList.length"
        class="relative z-10 mb-5 rounded-2xl border border-amber-400/50 bg-amber-950/40 p-4 text-left"
      >
        <p class="font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-300 mb-2">
          🎖️ Новые достижения:
        </p>
        <div v-for="(ach, idx) in achievementsList" :key="idx" class="text-xs font-bold text-amber-100">
          ✦ «{{ typeof ach === 'string' ? ach : ach.title }}»
        </div>
      </div>

      <p v-if="message" class="relative z-10 mb-4 text-[11px] text-amber-200/55">{{ message }}</p>

      <div class="relative z-10 flex justify-center">
        <button
          type="button"
          class="flex min-h-[50px] w-full sm:w-auto min-w-[240px] items-center justify-center gap-2 rounded-2xl border border-amber-400 bg-gradient-to-r from-amber-600 via-amber-500 to-amber-600 px-6 py-3 font-['Cinzel',serif] text-xs sm:text-sm font-black uppercase tracking-wider text-amber-950 shadow-[0_0_25px_rgba(245,158,11,0.4)] transition hover:brightness-110 active:scale-95"
          @click="$emit('continue')"
        >
          <span>{{ isPreview ? 'Вернуться в студию' : 'К дорожке уроков' }}</span>
          <span aria-hidden="true">➔</span>
        </button>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  summary: { type: Object, default: () => ({}) },
  lesson: { type: Object, default: () => ({}) },
  isPreview: { type: Boolean, default: false }
})

defineEmits(['continue'])

const baseXp = computed(() => Number(props.summary?.baseXp ?? props.summary?.base_xp ?? props.lesson?.xp_reward ?? 100))
const penaltyXp = computed(() => Number(props.summary?.penaltyXp ?? props.summary?.penalty_xp ?? 0))
const earnedXp = computed(() => Number(props.summary?.earnedXp ?? props.summary?.earned_xp ?? 0))
const totalXp = computed(() => Number(props.summary?.totalXp ?? props.summary?.total_xp ?? 0))
const errorsCount = computed(() => Number(props.summary?.errorsCount ?? props.summary?.errors_count ?? 0))
const totalQuestions = computed(() => Number(props.summary?.totalQuestions ?? props.summary?.total_questions ?? 8))
const isRepeated = computed(() => Boolean(props.summary?.isRepeated ?? props.summary?.is_repeated))
const streakDays = computed(() => Number(props.summary?.streakDays ?? props.summary?.streak_days ?? 0))
const message = computed(() => props.summary?.message ?? '')
const achievementsList = computed(() => props.summary?.newAchievements || props.summary?.unlocked_achievements || [])

const accuracyPercent = computed(() => {
  if (totalQuestions.value <= 0) return 100
  const correct = Math.max(0, totalQuestions.value - errorsCount.value)
  return Math.round((correct / totalQuestions.value) * 100)
})
</script>
