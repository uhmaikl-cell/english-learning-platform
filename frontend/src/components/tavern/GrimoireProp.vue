<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\english-platform\frontend\src\components\tavern\GrimoireProp.vue -->
  <button
    type="button"
    class="grimoire group relative flex w-full flex-col items-center justify-end focus:outline-none focus-visible:ring-2 focus-visible:ring-amber-300/70"
    title="Открыть гримуар — личный словарь героя"
    aria-label="Открыть гримуар и перейти в словарь"
    @click="$emit('open')"
  >
    <span class="grimoire-glow" aria-hidden="true"></span>

    <span class="grimoire-book relative block">
      <img
        src="/book_closed.png"
        alt=""
        class="grimoire-img h-full w-full object-contain"
        draggable="false"
      />
      <span class="grimoire-spark" aria-hidden="true">✦</span>
    </span>

    <span class="grimoire-label mt-1.5 flex items-center gap-1 font-['Cinzel',serif] text-[8px] font-black uppercase tracking-[0.18em] text-amber-200/65 transition-colors group-hover:text-amber-100 sm:text-[9px]">
      <span class="text-[7px] text-amber-400/70">⚜</span>
      Гримуар
    </span>
    <span class="hidden text-[8px] font-semibold text-amber-200/30 sm:block">словарь героя</span>
  </button>
</template>

<script setup>
defineEmits(['open'])
</script>

<style scoped>
.grimoire {
  -webkit-tap-highlight-color: transparent;
  touch-action: manipulation;
}

.grimoire-book {
  width: clamp(48px, 9vw, 116px);
  aspect-ratio: 1 / 0.86;
  transition: transform 0.35s cubic-bezier(0.16, 1, 0.3, 1), filter 0.35s ease;
  transform-origin: bottom center;
  filter: drop-shadow(0 10px 16px rgba(0, 0, 0, 0.85));
  z-index: 2;
}

.grimoire-img {
  user-select: none;
  -webkit-user-drag: none;
}

.grimoire-glow {
  position: absolute;
  left: 50%;
  bottom: 16%;
  width: 130%;
  height: 70%;
  transform: translateX(-50%);
  border-radius: 50%;
  background: radial-gradient(ellipse at 50% 55%, rgba(251, 191, 36, 0.55), transparent 68%);
  opacity: 0;
  filter: blur(10px);
  transition: opacity 0.35s ease;
  pointer-events: none;
  z-index: 1;
}

.grimoire-spark {
  position: absolute;
  right: 8%;
  top: 4%;
  font-size: 10px;
  color: #fde68a;
  opacity: 0;
  transform: scale(0.5);
  transition: opacity 0.3s ease, transform 0.45s cubic-bezier(0.16, 1, 0.3, 1);
  text-shadow: 0 0 10px rgba(251, 191, 36, 0.95);
}

.grimoire:hover .grimoire-book,
.grimoire:focus-visible .grimoire-book {
  transform: translateY(-10px) rotate(-2.2deg) scale(1.045);
  filter:
    drop-shadow(0 18px 24px rgba(0, 0, 0, 0.8))
    drop-shadow(0 0 18px rgba(245, 158, 11, 0.55));
}

.grimoire:hover .grimoire-glow,
.grimoire:focus-visible .grimoire-glow {
  opacity: 1;
}

.grimoire:hover .grimoire-spark,
.grimoire:focus-visible .grimoire-spark {
  opacity: 1;
  transform: scale(1) translateY(-2px);
}

.grimoire:active .grimoire-book {
  transform: translateY(-4px) scale(0.99);
  transition-duration: 0.1s;
}

@media (prefers-reduced-motion: reduce) {
  .grimoire-book,
  .grimoire-glow,
  .grimoire-spark {
    transition: none !important;
  }
}
</style>
