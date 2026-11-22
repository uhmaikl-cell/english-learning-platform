<template>
  <div class="mx-auto w-full max-w-2xl px-3 pb-10 pt-4 sm:px-6 sm:pt-8">
    <div class="summary-card relative overflow-hidden rounded-[28px] border border-amber-500/45 bg-[linear-gradient(180deg,#24160c_0%,#140c06_58%,#090502_100%)] px-4 py-6 text-center shadow-[0_30px_80px_-20px_rgba(0,0,0,.95),0_0_40px_-10px_rgba(245,158,11,.28),inset_0_1px_0_rgba(255,255,255,.08)] sm:px-8 sm:py-8">
      <!-- Декоративные лучи -->
      <div class="pointer-events-none absolute inset-0 opacity-70">
        <div class="absolute left-1/2 top-[-120px] h-[260px] w-[420px] -translate-x-1/2 rounded-full bg-amber-400/10 blur-3xl"></div>
        <div class="absolute -left-16 bottom-0 h-40 w-40 rounded-full bg-emerald-500/5 blur-3xl"></div>
        <div class="absolute -right-16 bottom-0 h-40 w-40 rounded-full bg-amber-500/5 blur-3xl"></div>
      </div>

      <div class="relative z-10">
        <div class="mx-auto mb-2 flex h-20 w-20 items-center justify-center rounded-full border border-amber-300/40 bg-[radial-gradient(circle_at_35%_25%,#fde68a_0%,#d97706_38%,#7c2d12_100%)] text-4xl shadow-[0_0_36px_rgba(245,158,11,.35),inset_0_2px_0_rgba(255,255,255,.4)]">
          🏆
        </div>

        <p class="font-['Cinzel',serif] text-[10px] font-black uppercase tracking-[0.28em] text-amber-300/70">
          Испытание завершено
        </p>
        <h2 class="mt-1 font-['Cinzel',serif] text-xl font-black leading-tight text-amber-100 sm:text-2xl">
          {{ isRepeated ? 'Колода пройдена повторно!' : 'Колода успешно пройдена!' }}
        </h2>
        <p class="mx-auto mt-1.5 max-w-md text-[11px] leading-relaxed text-amber-100/50 sm:text-xs">
          {{ lesson?.title }} · {{ lesson?.level || 'A1' }} · опыт и реликвии занесены в летопись гильдии.
        </p>

        <!-- Разбивка опыта -->
        <div class="mt-5 rounded-2xl border border-amber-800/50 bg-black/30 p-3 text-left shadow-[inset_0_2px_12px_rgba(0,0,0,.45)] sm:p-4">
          <div class="flex items-center justify-between gap-3 text-[11px] font-semibold sm:text-xs">
            <span class="text-amber-100/55">⚜ Базовый опыт колоды</span>
            <span class="font-black text-amber-300">+{{ baseXp }} XP</span>
          </div>
          <div class="mt-2 flex items-center justify-between gap-3 text-[11px] font-semibold sm:text-xs">
            <span class="text-amber-100/55">💔 Штраф за ошибки ({{ errorsCount }})</span>
            <span class="font-black" :class="penaltyXp > 0 ? 'text-red-400' : 'text-emerald-400'">
              {{ penaltyXp > 0 ? '−' + penaltyXp : '0' }} XP
            </span>
          </div>
          <div v-if="isRepeated" class="mt-2 flex items-center justify-between gap-3 text-[11px] font-semibold sm:text-xs">
            <span class="text-amber-100/55">♻ Антифарминг множитель</span>
            <span class="font-black text-orange-300">0.5×</span>
          </div>
          <div class="my-3 h-px bg-gradient-to-r from-transparent via-amber-700/50 to-transparent"></div>
          <div class="flex items-center justify-between gap-3">
            <span class="font-['Cinzel',serif] text-[11px] font-black uppercase tracking-wider text-amber-200/70 sm:text-xs">
              Итоговый опыт
            </span>
            <span class="font-['Cinzel',serif] text-xl font-black text-amber-200 drop-shadow-[0_0_10px_rgba(245,158,11,.55)] sm:text-2xl">
              +{{ earnedXp }} XP
            </span>
          </div>
        </div>

        <!-- Мини-статистика -->
        <div class="mt-3 grid grid-cols-3 gap-2 sm:gap-3">
          <div class="stat-box">
            <span class="text-lg">⚡</span>
            <span class="stat-value">{{ totalXp }}</span>
            <span class="stat-label">Всего XP</span>
          </div>
          <div class="stat-box">
            <span class="text-lg">🔥</span>
            <span class="stat-value">{{ streakDays }} дн.</span>
            <span class="stat-label">Серия</span>
          </div>
          <div class="stat-box">
            <span class="text-lg">❤️</span>
            <span class="stat-value">{{ lives }} / {{ maxLives }}</span>
            <span class="stat-label">Жизни</span>
          </div>
        </div>

        <!-- Достижения -->
        <div
          v-if="newAchievements.length"
          class="mt-4 flex items-start gap-3 rounded-2xl border border-amber-400/35 bg-amber-500/10 p-3 text-left"
        >
          <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-amber-400/15 text-xl">🎖️</span>
          <div class="min-w-0">
            <p class="text-[10px] font-black uppercase tracking-wider text-amber-300/80">Новое достижение</p>
            <p v-for="achievement in newAchievements" :key="achievement" class="break-words text-xs font-bold text-amber-100">
              «{{ achievement }}»
            </p>
          </div>
        </div>

        <p v-if="message" class="mt-4 break-words text-[10px] leading-relaxed text-amber-100/35">
          {{ message }}
        </p>

        <button
          type="button"
          class="mt-5 flex w-full items-center justify-center gap-2 rounded-2xl border border-amber-300/60 bg-[linear-gradient(180deg,#fbbf24_0%,#d97706_55%,#92400e_100%)] px-5 py-3.5 font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-950 shadow-[0_10px_28px_-10px_rgba(245,158,11,.65),inset_0_1px_0_rgba(255,255,255,.5)] transition-all duration-200 hover:-translate-y-0.5 hover:brightness-110 active:scale-[0.98] sm:text-sm"
          @click="$emit('continue')"
        >
          <span>⚜ Вернуться к столу с картами</span>
          <span class="text-base">➔</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  summary: { type: Object, required: true },
  lesson: { type: Object, default: null }
})

defineEmits(['continue'])

const baseXp = computed(() => props.summary.baseXp ?? 100)
const penaltyXp = computed(() => props.summary.penaltyXp ?? 0)
const earnedXp = computed(() => props.summary.earnedXp ?? 0)
const totalXp = computed(() => props.summary.totalXp ?? 0)
const streakDays = computed(() => props.summary.streakDays ?? 0)
const lives = computed(() => props.summary.lives ?? 5)
const maxLives = computed(() => props.summary.maxLives ?? 5)
const errorsCount = computed(() => props.summary.errorsCount ?? 0)
const newAchievements = computed(() => props.summary.newAchievements ?? [])
const isRepeated = computed(() => Boolean(props.summary.isRepeated))
const message = computed(() => props.summary.message ?? '')
</script>

<style scoped>
.summary-card::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background:
    radial-gradient(circle at 50% 0%, rgba(255, 255, 255, 0.09), transparent 38%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.018) 0px,
      rgba(255, 255, 255, 0.018) 1px,
      transparent 1px,
      transparent 5px
    );
  pointer-events: none;
}

.stat-box {
  display: flex;
  min-width: 0;
  flex-direction: column;
  align-items: center;
  gap: 0.1rem;
  border-radius: 0.9rem;
  border: 1px solid rgba(146, 64, 14, 0.45);
  background: linear-gradient(180deg, rgba(44, 27, 15, 0.85), rgba(17, 10, 5, 0.95));
  padding: 0.6rem 0.35rem;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05);
}

.stat-value {
  font-family: 'Cinzel', serif;
  font-size: 0.8rem;
  font-weight: 900;
  color: #fde68a;
  line-height: 1.1;
}

.stat-label {
  font-size: 0.58rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: rgba(253, 230, 138, 0.4);
}
</style>
