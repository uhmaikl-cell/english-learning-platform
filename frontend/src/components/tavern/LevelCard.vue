<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\english-platform\frontend\src\components\tavern\LevelCard.vue -->
  <button
    type="button"
    class="level-card group relative shrink-0 snap-center text-left focus:outline-none"
    :class="{ 'is-active': active }"
    :style="{ '--tilt': `${tilt}deg`, '--delay': `${(index % 5) * 0.18}s` }"
    :aria-pressed="active"
    :aria-label="`Уровень ${level.code} — ${level.name}${active ? ', выбран' : ''}`"
    @click="$emit('select', level.id)"
  >
    <!-- Аура под картой -->
    <span class="level-card__aura" aria-hidden="true"></span>

    <span class="level-card__frame">
      <!-- Декоративная рамка и уголки -->
      <span class="level-card__inner-line" aria-hidden="true"></span>
      <span class="level-corner tl" aria-hidden="true">❧</span>
      <span class="level-corner tr" aria-hidden="true">❧</span>
      <span class="level-corner bl" aria-hidden="true">❧</span>
      <span class="level-corner br" aria-hidden="true">❧</span>

      <!-- Верхняя строка: код CEFR и ступень -->
      <span class="relative z-10 flex items-center justify-between gap-1 px-2.5 pt-2">
        <span class="font-['Cinzel',serif] text-[17px] font-black leading-none tracking-wide text-amber-100 drop-shadow-[0_2px_4px_rgba(0,0,0,.8)] sm:text-lg">
          {{ level.code }}
        </span>
        <span class="rounded-full border border-amber-400/25 bg-black/35 px-1.5 py-0.5 text-[7px] font-black uppercase tracking-[0.12em] text-amber-200/70">
          {{ level.badge }}
        </span>
      </span>

      <!-- Медальон уровня -->
      <span class="level-medallion relative z-10 mx-2.5 mt-1.5 flex h-9 items-center justify-center rounded-lg border border-amber-400/25 text-lg sm:h-10 sm:text-xl">
        {{ level.icon }}
      </span>

      <!-- Название -->
      <span class="relative z-10 mt-1.5 block px-2.5 font-['Cinzel',serif] text-[10.5px] font-black leading-tight text-amber-50 sm:text-[11px]">
        {{ level.name }}
      </span>
      <span class="relative z-10 mt-1 line-clamp-2 block px-2.5 text-[8.5px] leading-snug text-amber-100/45 sm:text-[9px]">
        {{ level.subtitle }}
      </span>

      <!-- Подвал карты -->
      <span class="relative z-10 mt-auto flex items-center justify-between gap-1 px-2.5 pb-2 pt-2">
        <span class="text-[7.5px] font-bold uppercase tracking-[0.14em] text-amber-300/45">
          {{ level.totalLessons || 6 }} карт
        </span>
        <span class="level-rune" aria-hidden="true">⚜</span>
      </span>

      <!-- Бегущий блик -->
      <span class="level-card__shine" aria-hidden="true"></span>

      <!-- Метка выбранной карты -->
      <span v-if="active" class="level-card__mark" aria-hidden="true">ВЫБРАНО</span>
    </span>
  </button>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  level: { type: Object, required: true },
  active: { type: Boolean, default: false },
  index: { type: Number, default: 0 }
})

defineEmits(['select'])

// Небольшой разброс наклона создаёт ощущение карт, разложенных рукой
const tilt = computed(() => [-2.4, 1.8, -1.2, 2.2, -1.8][props.index % 5])
</script>

<style scoped>
.level-card {
  --tilt: 0deg;
  width: 112px;
  height: 168px;
  perspective: 900px;
  transform: rotate(var(--tilt));
  transition: transform 0.32s cubic-bezier(0.16, 1, 0.3, 1), filter 0.32s ease;
  -webkit-tap-highlight-color: transparent;
  touch-action: manipulation;
}

@media (min-width: 640px) {
  .level-card {
    width: 108px;
    height: 170px;
  }
}

.level-card:hover,
.level-card:focus-visible {
  transform: translateY(-16px) scale(1.055) rotate(0deg);
  z-index: 30;
  filter: brightness(1.05);
}

.level-card:active {
  transform: translateY(-10px) scale(1.02);
}

.level-card.is-active {
  transform: translateY(-11px) rotate(0deg);
  z-index: 20;
}

.level-card.is-active:hover {
  transform: translateY(-17px) scale(1.05);
}

/* ── Литой корпус карты ─────────────────────────────────────────── */
.level-card__frame {
  position: relative;
  display: flex;
  height: 100%;
  width: 100%;
  flex-direction: column;
  overflow: hidden;
  border-radius: 0.9rem;
  border: 1px solid rgba(146, 64, 14, 0.85);
  background:
    radial-gradient(ellipse at 50% 0%, rgba(245, 158, 11, 0.18), transparent 58%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.018) 0px,
      rgba(255, 255, 255, 0.018) 1px,
      transparent 1px,
      transparent 4px
    ),
    linear-gradient(180deg, #2c1a0d 0%, #170d06 58%, #0c0603 100%);
  box-shadow:
    0 18px 30px -14px rgba(0, 0, 0, 0.95),
    0 2px 0 rgba(255, 224, 160, 0.08) inset,
    inset 0 0 26px rgba(0, 0, 0, 0.55);
  transition: box-shadow 0.32s ease, border-color 0.32s ease;
  animation: card-rest 5.5s ease-in-out var(--delay) infinite;
}

.level-card:hover .level-card__frame,
.level-card:focus-visible .level-card__frame {
  border-color: rgba(251, 191, 36, 0.9);
  box-shadow:
    0 26px 46px -16px rgba(0, 0, 0, 0.95),
    0 0 34px -6px rgba(245, 158, 11, 0.55),
    inset 0 0 30px rgba(245, 158, 11, 0.12);
  animation: card-wobble 1.8s ease-in-out infinite;
}

.level-card.is-active .level-card__frame {
  border-color: rgba(253, 230, 138, 0.95);
  box-shadow:
    0 26px 48px -16px rgba(0, 0, 0, 0.95),
    0 0 38px -4px rgba(245, 158, 11, 0.65),
    inset 0 0 34px rgba(245, 158, 11, 0.16);
}

.level-card__inner-line {
  position: absolute;
  inset: 4px;
  border-radius: 0.7rem;
  border: 1px solid rgba(245, 158, 11, 0.16);
  pointer-events: none;
  z-index: 1;
}

.level-card.is-active .level-card__inner-line,
.level-card:hover .level-card__inner-line {
  border-color: rgba(253, 230, 138, 0.35);
}

.level-card__aura {
  position: absolute;
  inset: 8% -12% -14%;
  border-radius: 50%;
  background: radial-gradient(ellipse at 50% 60%, rgba(245, 158, 11, 0.5), transparent 68%);
  opacity: 0;
  filter: blur(12px);
  transition: opacity 0.35s ease;
  pointer-events: none;
  z-index: 0;
}

.level-card:hover .level-card__aura,
.level-card.is-active .level-card__aura {
  opacity: 1;
}

.level-medallion {
  background:
    radial-gradient(circle at 35% 28%, rgba(252, 211, 77, 0.24), transparent 60%),
    linear-gradient(180deg, rgba(60, 33, 15, 0.9), rgba(20, 11, 5, 0.95));
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08);
  transition: transform 0.3s ease;
}

.level-card:hover .level-medallion {
  transform: translateY(-1px) scale(1.06);
}

.level-card.is-active .level-medallion {
  background:
    radial-gradient(circle at 35% 28%, rgba(252, 211, 77, 0.5), transparent 62%),
    linear-gradient(180deg, #92400e, #451a03);
}

.level-corner {
  position: absolute;
  z-index: 2;
  font-size: 8px;
  line-height: 1;
  color: rgba(245, 158, 11, 0.28);
  pointer-events: none;
}
.level-corner.tl { top: 5px; left: 6px; }
.level-corner.tr { top: 5px; right: 6px; transform: rotate(90deg); }
.level-corner.bl { bottom: 5px; left: 6px; transform: rotate(-90deg); }
.level-corner.br { bottom: 5px; right: 6px; transform: rotate(180deg); }

.level-card:hover .level-corner,
.level-card.is-active .level-corner {
  color: rgba(253, 230, 138, 0.6);
}

.level-rune {
  font-size: 9px;
  color: rgba(245, 158, 11, 0.55);
  transition: text-shadow 0.3s ease, color 0.3s ease;
}

.level-card:hover .level-rune,
.level-card.is-active .level-rune {
  color: #fcd34d;
  text-shadow: 0 0 10px rgba(245, 158, 11, 0.9);
}

/* ── Блик, пробегающий по карте ─────────────────────────────────── */
.level-card__shine {
  position: absolute;
  inset: 0;
  z-index: 3;
  pointer-events: none;
  background: linear-gradient(
    115deg,
    transparent 30%,
    rgba(255, 245, 200, 0.16) 45%,
    transparent 60%
  );
  transform: translateX(-130%);
}

.level-card:hover .level-card__shine,
.level-card.is-active .level-card__shine {
  animation: card-shine 2.6s ease-in-out infinite;
}

/* ── Метка выбранной карты ──────────────────────────────────────── */
.level-card__mark {
  position: absolute;
  left: 50%;
  top: -1px;
  z-index: 4;
  transform: translate(-50%, -50%);
  border-radius: 999px;
  border: 1px solid rgba(120, 53, 15, 0.6);
  background: linear-gradient(180deg, #fcd34d, #d97706);
  padding: 1.5px 8px;
  font-size: 7px;
  font-weight: 900;
  letter-spacing: 0.16em;
  color: #3b1a04;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.6);
  white-space: nowrap;
}

/* ── Живые покачивания ──────────────────────────────────────────── */
@keyframes card-rest {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-2px); }
}

@keyframes card-wobble {
  0%, 100% { transform: rotate(-0.7deg) translateY(0); }
  25% { transform: rotate(0.6deg) translateY(-1px); }
  50% { transform: rotate(-0.4deg) translateY(0); }
  75% { transform: rotate(0.8deg) translateY(-1px); }
}

@keyframes card-shine {
  0%, 55% { transform: translateX(-130%); }
  85%, 100% { transform: translateX(130%); }
}

@media (prefers-reduced-motion: reduce) {
  .level-card,
  .level-card__frame,
  .level-card__aura,
  .level-card__shine,
  .level-medallion {
    animation: none !important;
    transition: none !important;
  }
}
</style>
