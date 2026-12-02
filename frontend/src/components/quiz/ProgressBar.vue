<template>
  <header class="relative z-30 w-full shrink-0">
    <!-- Мягкое затемнение под HUD, чтобы золото читалось на любой текстуре -->
    <div class="pointer-events-none absolute inset-0 bg-gradient-to-b from-black/95 via-[#120b06]/85 to-transparent"></div>

    <div class="relative mx-auto flex w-full max-w-[1480px] items-center gap-2.5 px-3 pb-3 pt-3 sm:gap-4 sm:px-6 lg:px-10 sm:pb-4 sm:pt-4">
      <!-- Кнопка выхода из испытания -->
      <button
        type="button"
        class="group relative flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-amber-700/60 bg-gradient-to-b from-[#2a1a0e] to-[#120a05] text-amber-300/80 shadow-[0_4px_14px_rgba(0,0,0,.75),inset_0_1px_0_rgba(255,255,255,.08)] transition-all duration-200 hover:border-red-400/70 hover:text-red-300 active:scale-95 sm:h-11 sm:w-11"
        aria-label="Покинуть испытание"
        @click="$emit('exit')"
      >
        <span class="text-base leading-none transition-transform duration-200 group-hover:rotate-90 sm:text-lg">✕</span>
      </button>

      <!-- Центральный блок прогресса -->
      <div class="min-w-0 flex-1">
        <div class="mb-1.5 flex items-end justify-between gap-2">
          <div class="flex min-w-0 items-center gap-2">
            <span class="hidden font-['Cinzel',serif] text-[9px] font-black uppercase tracking-[0.24em] text-amber-200/55 min-[410px]:inline sm:text-[10px]">
              Испытание
            </span>
            <span class="rounded-full border border-amber-400/25 bg-amber-950/70 px-2 py-0.5 text-[10px] font-black tabular-nums text-amber-200 shadow-[inset_0_1px_0_rgba(255,255,255,.06)]">
              {{ current + 1 }} <span class="text-amber-500/70">/</span> {{ total }}
            </span>
            <!-- Процент прохождения: подсказывает, сколько карт осталось до итогов -->
            <span class="hidden text-[10px] font-black tabular-nums text-amber-300/60 min-[360px]:inline">
              {{ percent }}%
            </span>
            <span
              v-if="errors > 0"
              class="hidden rounded-full border border-red-500/25 bg-red-950/50 px-2 py-0.5 text-[9px] font-bold text-red-300/90 min-[430px]:inline"
            >
              Ошибок: {{ errors }}
            </span>
          </div>

          <div class="flex items-center gap-1.5">
            <span
              v-if="combo >= 2"
              class="flex items-center gap-1 rounded-full border border-amber-300/60 bg-amber-500/20 px-2 py-0.5 text-[10px] font-black text-amber-200 shadow-[0_0_12px_rgba(245,158,11,0.35)] animate-pulse"
              title="Серия верных ответов подряд"
            >
              🔥 x{{ combo >= 4 ? '2.0' : '1.5' }}
            </span>
            <span
              v-if="xp > 0"
              class="hidden items-center gap-1 rounded-full border border-emerald-400/25 bg-emerald-950/45 px-2 py-0.5 text-[10px] font-black text-emerald-300 shadow-[inset_0_1px_0_rgba(255,255,255,.05)] min-[360px]:flex"
            >
              <span class="text-[9px]">⚡</span>
              +{{ xp }} XP
            </span>
            <span
              v-if="streak > 0"
              class="hidden items-center gap-1 rounded-full border border-orange-400/20 bg-orange-950/35 px-2 py-0.5 text-[10px] font-bold text-orange-300/90 sm:flex"
            >
              🔥 {{ streak }}
            </span>
            <!-- Быстрый доступ к звуковому сопровождению (Web Audio API) -->
            <button
              type="button"
              class="flex h-6 w-6 items-center justify-center rounded-full border border-amber-700/40 bg-amber-950/55 text-[11px] text-amber-300/80 transition hover:border-amber-400/60 hover:text-amber-200 active:scale-90"
              :aria-label="isMuted ? 'Включить звук' : 'Выключить звук'"
              :aria-pressed="isMuted"
              :title="isMuted ? 'Звук выключен' : 'Звук включён'"
              @click="toggleMute"
            >
              {{ isMuted ? '🔇' : '🔊' }}
            </button>
          </div>
        </div>

        <!-- Полоса прогресса: латунная оправа, глубокая тень, блик по заливке -->
        <div
          class="relative h-[18px] overflow-hidden rounded-full border border-amber-900/80 bg-black/70 p-[3px] shadow-[inset_0_2px_7px_rgba(0,0,0,.9),0_1px_0_rgba(255,255,255,.05)]"
          role="progressbar"
          :aria-valuenow="percent"
          :aria-valuetext="`Пройдено ${current + 1} из ${total} карт, ${percent}%`"
          aria-valuemin="0"
          aria-valuemax="100"
          :aria-label="`Прогресс испытания: ${current + 1} из ${total}`"
        >
          <div class="relative h-full overflow-hidden rounded-full bg-[#0a0603]">
            <div
              class="progress-fill absolute inset-y-0 left-0 rounded-full transition-[width] duration-500 ease-out"
              :style="{ width: percent + '%' }"
            >
              <span class="progress-shine absolute inset-0"></span>
            </div>

            <!-- Рунные деления между карточками -->
            <div v-if="total > 1 && total <= 16" class="pointer-events-none absolute inset-0">
              <span
                v-for="i in total - 1"
                :key="i"
                class="absolute inset-y-0 w-px bg-black/35"
                :style="{ left: (i / total) * 100 + '%' }"
              ></span>
            </div>

            <!-- Внутренний блик стекла -->
            <div class="pointer-events-none absolute inset-x-0 top-0 h-1/2 rounded-t-full bg-white/[0.07]"></div>
          </div>
        </div>
      </div>

      <!-- Жизни: кованые сердечки -->
      <div
        class="flex shrink-0 items-center gap-0.5 sm:gap-1"
        :class="{ 'hearts-shake': shaking, 'hearts-danger': lives > 0 && lives <= 1 }"
        :aria-label="`Жизни: ${lives} из ${maxLives}`"
      >
        <svg
          v-for="i in maxLives"
          :key="i"
          viewBox="0 0 24 24"
          class="heart h-[18px] w-[18px] transition-all duration-300 sm:h-5 sm:w-5"
          :class="i <= lives ? 'heart-alive' : 'heart-dead'"
          aria-hidden="true"
        >
          <path
            d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"
            fill="currentColor"
          />
        </svg>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed, ref, watch, onUnmounted } from 'vue'
import { useSound } from '../../composables/useSound'

const props = defineProps({
  current: { type: Number, default: 0 },
  total: { type: Number, default: 1 },
  lives: { type: Number, default: 5 },
  maxLives: { type: Number, default: 5 },
  xp: { type: Number, default: 0 },
  streak: { type: Number, default: 0 },
  combo: { type: Number, default: 0 },
  errors: { type: Number, default: 0 }
})

defineEmits(['exit'])

const { isMuted, toggleMute } = useSound()

const percent = computed(() => {
  if (!props.total) return 0
  return Math.max(0, Math.min(100, Math.round(((props.current + 1) / props.total) * 100)))
})

const shaking = ref(false)
let shakeTimer = null

watch(
  () => props.lives,
  (next, prev) => {
    if (next < prev) {
      shaking.value = true
      clearTimeout(shakeTimer)
      shakeTimer = setTimeout(() => { shaking.value = false }, 520)
    }
  }
)

onUnmounted(() => clearTimeout(shakeTimer))
</script>

<style scoped>
.progress-fill {
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.38) 0%, rgba(255, 255, 255, 0.04) 38%, transparent 55%),
    linear-gradient(90deg, #b45309 0%, #d97706 34%, #f59e0b 62%, #fcd34d 100%);
  box-shadow:
    0 0 10px rgba(245, 158, 11, 0.55),
    0 0 22px rgba(245, 158, 11, 0.22),
    inset 0 1px 0 rgba(255, 255, 255, 0.35);
  position: relative;
  overflow: hidden;
}

.progress-shine {
  display: block;
  background: linear-gradient(
    110deg,
    transparent 18%,
    rgba(255, 255, 255, 0.42) 42%,
    transparent 62%
  );
  transform: translateX(-110%);
  animation: progress-shimmer 2.8s ease-in-out infinite;
}

@keyframes progress-shimmer {
  0%, 38% { transform: translateX(-110%); }
  72%, 100% { transform: translateX(110%); }
}

.heart-alive {
  color: #ef4444;
  filter: drop-shadow(0 0 5px rgba(239, 68, 68, 0.75)) drop-shadow(0 1px 1px rgba(0, 0, 0, 0.8));
}

.heart-dead {
  color: #3f2a20;
  filter: grayscale(1);
  opacity: 0.45;
  transform: scale(0.88);
}

.hearts-shake {
  animation: hearts-shake 0.5s cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
}

@keyframes hearts-shake {
  10%, 90% { transform: translateX(-1px); }
  20%, 80% { transform: translateX(2px); }
  30%, 50%, 70% { transform: translateX(-4px); }
  40%, 60% { transform: translateX(4px); }
}

/* Последняя жизнь: сердца мягко пульсируют, предупреждая об опасности */
.hearts-danger {
  animation: hearts-danger 1.4s ease-in-out infinite;
}

@keyframes hearts-danger {
  0%, 100% { filter: drop-shadow(0 0 0 rgba(239, 68, 68, 0)); }
  50% { filter: drop-shadow(0 0 8px rgba(239, 68, 68, 0.65)); }
}

/* Уважаем системную настройку «уменьшить движение» */
@media (prefers-reduced-motion: reduce) {
  .progress-shine,
  .hearts-danger,
  .hearts-shake {
    animation: none !important;
  }

  .progress-fill {
    transition: none !important;
  }
}
</style>
