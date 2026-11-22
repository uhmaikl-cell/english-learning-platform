<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\english-platform\frontend\src\components\tavern\HeartRelic.vue -->
  <button
    type="button"
    class="heart-relic group relative flex w-full flex-col items-center justify-end focus:outline-none focus-visible:ring-2 focus-visible:ring-red-300/70"
    title="Реликвия Сердца — испытание «Крестики-нолики»"
    aria-label="Открыть мини-игру Крестики-нолики"
    @click="$emit('open')"
  >
    <span class="heart-glow" aria-hidden="true"></span>

    <span class="heart-body relative block">
      <img
        src="/heart_statue.png"
        alt=""
        class="heart-img h-full w-full object-contain"
        draggable="false"
      />
      <span class="heart-pulse-ring" aria-hidden="true"></span>
    </span>

    <span class="heart-label mt-1.5 flex items-center gap-1 font-['Cinzel',serif] text-[8px] font-black uppercase tracking-[0.18em] text-red-200/70 transition-colors group-hover:text-red-100 sm:text-[9px]">
      <span class="text-[7px] text-red-400/80">❤</span>
      Сердце
    </span>
    <span class="hidden text-[8px] font-semibold text-amber-200/30 sm:block">испытание крупье</span>

    <!-- Заряд жизни -->
    <span class="lives-badge absolute right-0 top-0 rounded-full border border-red-400/35 bg-black/60 px-1.5 py-0.5 text-[8px] font-black tabular-nums text-red-200 shadow-[0_4px_10px_rgba(0,0,0,.7)]">
      {{ lives }}/5
    </span>
  </button>
</template>

<script setup>
import { computed } from 'vue'
import { usePlayerStore } from '../../stores/player'

defineEmits(['open'])

const playerStore = usePlayerStore()
const lives = computed(() => playerStore.lives)
</script>

<style scoped>
.heart-relic {
  -webkit-tap-highlight-color: transparent;
  touch-action: manipulation;
}

.heart-body {
  width: clamp(46px, 8.6vw, 102px);
  aspect-ratio: 1 / 1.14;
  transform-origin: center 62%;
  animation: heart-beat 2.6s ease-in-out infinite;
  filter:
    drop-shadow(0 10px 16px rgba(0, 0, 0, 0.85))
    drop-shadow(0 0 10px rgba(239, 68, 68, 0.3));
  transition: filter 0.3s ease;
  z-index: 2;
}

.heart-img {
  user-select: none;
  -webkit-user-drag: none;
}

.heart-glow {
  position: absolute;
  left: 50%;
  bottom: 20%;
  width: 140%;
  height: 78%;
  transform: translateX(-50%);
  border-radius: 50%;
  background: radial-gradient(ellipse at 50% 55%, rgba(239, 68, 68, 0.55), rgba(120, 20, 20, 0.12) 55%, transparent 72%);
  opacity: 0.55;
  filter: blur(10px);
  transition: opacity 0.3s ease;
  pointer-events: none;
  z-index: 1;
}

.heart-pulse-ring {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 70%;
  height: 62%;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  border: 1px solid rgba(248, 113, 113, 0.45);
  opacity: 0;
  pointer-events: none;
}

.heart-relic:hover .heart-body,
.heart-relic:focus-visible .heart-body {
  animation: heart-beat-hover 0.95s ease-in-out infinite;
  filter:
    drop-shadow(0 16px 22px rgba(0, 0, 0, 0.8))
    drop-shadow(0 0 26px rgba(239, 68, 68, 0.8));
}

.heart-relic:hover .heart-glow,
.heart-relic:focus-visible .heart-glow {
  opacity: 1;
}

.heart-relic:hover .heart-pulse-ring {
  animation: heart-ring 1.6s ease-out infinite;
}

.heart-relic:active .heart-body {
  transform: scale(0.96);
}

.lives-badge {
  z-index: 3;
}

@keyframes heart-beat {
  0%, 100% { transform: scale(1); }
  12% { transform: scale(1.06); }
  24% { transform: scale(0.99); }
  36% { transform: scale(1.045); }
  52% { transform: scale(1); }
}

@keyframes heart-beat-hover {
  0%, 100% { transform: scale(1.04); }
  14% { transform: scale(1.12); }
  28% { transform: scale(1.01); }
  42% { transform: scale(1.09); }
  60% { transform: scale(1.04); }
}

@keyframes heart-ring {
  0% { opacity: 0.8; transform: translate(-50%, -50%) scale(0.75); }
  100% { opacity: 0; transform: translate(-50%, -50%) scale(1.5); }
}

@media (prefers-reduced-motion: reduce) {
  .heart-body,
  .heart-relic:hover .heart-body,
  .heart-pulse-ring {
    animation: none !important;
  }
}
</style>
