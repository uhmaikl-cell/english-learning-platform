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

    <span class="grimoire-label mt-1.5 flex items-center gap-1 font-['Cinzel',serif] text-[9px] font-black uppercase tracking-[0.18em] text-amber-100/85 transition-colors group-hover:text-amber-50 sm:text-[11px]">
      <span class="text-[8px] text-amber-300">⚜</span>
      Гримуар
    </span>
    <span class="hidden text-[9px] font-semibold text-amber-100/45 sm:block">словарь героя</span>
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
  width: clamp(54px, 10.4vw, 150px);
  aspect-ratio: 1 / 0.86;
  transition: transform 0.35s cubic-bezier(0.16, 1, 0.3, 1), filter 0.35s ease;
  transform-origin: bottom center;
  filter:
    drop-shadow(0 10px 16px rgba(40, 18, 4, 0.7))
    drop-shadow(0 0 2px rgba(255, 217, 112, 0.55))
    drop-shadow(0 0 12px rgba(245, 185, 66, 0.3));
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
  width: 150%;
  height: 80%;
  transform: translateX(-50%);
  border-radius: 50%;
  background:
    radial-gradient(ellipse at 50% 55%, rgba(255, 217, 112, 0.62), rgba(245, 185, 66, 0.18) 46%, transparent 70%);
  opacity: 0.38;
  filter: blur(12px);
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
    drop-shadow(0 18px 24px rgba(40, 18, 4, 0.65))
    drop-shadow(0 0 3px rgba(255, 236, 170, 0.95))
    drop-shadow(0 0 22px rgba(255, 217, 112, 0.72))
    drop-shadow(0 0 38px rgba(245, 158, 11, 0.42));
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
