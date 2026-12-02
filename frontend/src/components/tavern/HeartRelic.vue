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
      <span class="heart-sparkle" aria-hidden="true">✦</span>
    </span>

    <span class="heart-label mt-1.5 flex items-center gap-1 font-['Cinzel',serif] text-[9px] font-black uppercase tracking-[0.18em] text-red-100/85 transition-colors group-hover:text-white sm:text-[11px]">
      <span class="text-[8px] text-red-300">❤</span>
      Сердце
    </span>
    <span class="hidden text-[9px] font-semibold text-amber-100/40 sm:block">испытание крупье</span>

    <!-- Заряд жизни -->
    <span class="lives-badge absolute right-0 top-0 rounded-full border border-red-300/55 bg-black/60 px-2 py-0.5 text-[9px] font-black tabular-nums text-red-100 shadow-[0_4px_10px_rgba(0,0,0,.7),0_0_12px_-2px_rgba(239,68,68,.7)] sm:text-[11px]">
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
  width: clamp(52px, 10vw, 138px);
  aspect-ratio: 1 / 1.14;
  transform-origin: center 62%;
  animation: heart-beat 2.6s ease-in-out infinite;
  filter:
    drop-shadow(0 10px 16px rgba(40, 18, 4, 0.62))
    drop-shadow(0 0 3px rgba(255, 160, 160, 0.65))
    drop-shadow(0 0 18px rgba(239, 68, 68, 0.55))
    saturate(1.12)
    brightness(1.05);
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
  width: 155%;
  height: 86%;
  transform: translateX(-50%);
  border-radius: 50%;
  background: radial-gradient(ellipse at 50% 55%, rgba(255, 80, 80, 0.7), rgba(190, 24, 60, 0.2) 52%, transparent 74%);
  opacity: 0.7;
  filter: blur(11px);
  transition: opacity 0.3s ease;
  pointer-events: none;
  z-index: 1;
}

.heart-sparkle {
  position: absolute;
  right: 10%;
  top: 12%;
  z-index: 4;
  color: #fff3f3;
  font-size: 11px;
  line-height: 1;
  opacity: 0;
  text-shadow:
    0 0 6px rgba(255, 255, 255, 0.95),
    0 0 14px rgba(248, 113, 113, 0.95);
  animation: heart-sparkle 3.1s ease-in-out infinite;
  pointer-events: none;
}

.heart-pulse-ring {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 70%;
  height: 62%;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  border: 1px solid rgba(255, 130, 130, 0.6);
  box-shadow: 0 0 18px rgba(239, 68, 68, 0.45);
  opacity: 0;
  pointer-events: none;
}

.heart-relic:hover .heart-body,
.heart-relic:focus-visible .heart-body {
  animation: heart-beat-hover 0.95s ease-in-out infinite;
  filter:
    drop-shadow(0 16px 22px rgba(40, 18, 4, 0.58))
    drop-shadow(0 0 4px rgba(255, 200, 200, 0.9))
    drop-shadow(0 0 30px rgba(239, 68, 68, 0.9))
    saturate(1.2)
    brightness(1.08);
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

@keyframes heart-sparkle {
  0%, 100% { opacity: 0; transform: scale(0.4) rotate(0deg); }
  38% { opacity: 1; }
  62% { opacity: 0.85; transform: scale(1.15) rotate(24deg); }
  82% { opacity: 0; }
}

@media (prefers-reduced-motion: reduce) {
  .heart-body,
  .heart-relic:hover .heart-body,
  .heart-pulse-ring,
  .heart-sparkle {
    animation: none !important;
  }
}
</style>
