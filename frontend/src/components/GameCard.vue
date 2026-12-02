<template>
  <div
    class="game-card group relative w-full"
    :class="[`rarity-${rarity}`, { 'is-active': active, 'is-locked': locked }]"
  >
    <span class="game-card__aura" aria-hidden="true"></span>

    <span class="game-card__frame">
      <span class="game-card__inner">
        <span class="game-card__corner tl" aria-hidden="true">❧</span>
        <span class="game-card__corner tr" aria-hidden="true">❧</span>
        <span class="game-card__corner bl" aria-hidden="true">❧</span>
        <span class="game-card__corner br" aria-hidden="true">❧</span>

        <slot />

        <span class="game-card__foil" aria-hidden="true"></span>
      </span>
    </span>
  </div>
</template>

<script setup>
defineProps({
  rarity: {
    type: String,
    default: 'common',
    validator: (value) => ['common', 'uncommon', 'rare', 'epic', 'legendary', 'locked'].includes(value)
  },
  active: { type: Boolean, default: false },
  locked: { type: Boolean, default: false }
})
</script>

<style scoped>
.game-card {
  display: block;
  height: 100%;
  min-height: 112px;
  --frame-1: #e2b374;
  --frame-2: #9a5a27;
  --frame-3: #5a2d10;
  --frame-glow: rgba(226, 179, 116, 0.45);
  isolation: isolate;
}

.rarity-uncommon {
  --frame-1: #cfe9d7;
  --frame-2: #4f9a72;
  --frame-3: #1d4733;
  --frame-glow: rgba(110, 231, 183, 0.45);
}

.rarity-rare {
  --frame-1: #bcdcff;
  --frame-2: #3b7cc4;
  --frame-3: #13305a;
  --frame-glow: rgba(96, 165, 250, 0.55);
}

.rarity-epic {
  --frame-1: #e3c6ff;
  --frame-2: #8b44c9;
  --frame-3: #38105f;
  --frame-glow: rgba(192, 132, 252, 0.62);
}

.rarity-legendary {
  --frame-1: #fff3be;
  --frame-2: #e0a12a;
  --frame-3: #8f3a0d;
  --frame-glow: rgba(253, 186, 36, 0.78);
}

.rarity-locked {
  --frame-1: #9c8b78;
  --frame-2: #5f4c3c;
  --frame-3: #2c2119;
  --frame-glow: rgba(160, 140, 120, 0.28);
}

.game-card__frame {
  position: relative;
  display: block;
  width: 100%;
  height: 100%;
  padding: 2px;
  border-radius: 17px;
  background:
    linear-gradient(155deg, var(--frame-1) 0%, var(--frame-2) 42%, var(--frame-3) 78%, var(--frame-2) 100%);
  box-shadow:
    0 16px 30px -18px rgba(0, 0, 0, 0.85),
    0 0 0 1px rgba(30, 14, 4, 0.6),
    inset 0 1px 0 rgba(255, 255, 255, 0.38);
  transition: box-shadow 0.28s ease, filter 0.28s ease, transform 0.28s cubic-bezier(0.16, 1, 0.3, 1);
}

.game-card:hover .game-card__frame {
  transform: translateY(-3px);
  box-shadow:
    0 24px 40px -18px rgba(0, 0, 0, 0.9),
    0 0 0 1px rgba(255, 236, 170, 0.45),
    0 0 30px -6px var(--frame-glow),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
  filter: brightness(1.05) saturate(1.05);
}

.game-card.is-active .game-card__frame {
  box-shadow:
    0 20px 38px -18px rgba(0, 0, 0, 0.9),
    0 0 0 1px rgba(255, 236, 170, 0.6),
    0 0 30px -6px rgba(255, 191, 36, 0.65),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
}

.game-card__inner {
  position: relative;
  display: flex;
  height: 100%;
  flex-direction: column;
  overflow: hidden;
  border-radius: 15px;
  background:
    radial-gradient(ellipse at 12% 0%, rgba(255, 196, 70, 0.14) 0%, transparent 46%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.018) 0px,
      rgba(255, 255, 255, 0.018) 1px,
      transparent 1px,
      transparent 4px
    ),
    linear-gradient(180deg, rgba(62, 34, 16, 0.94) 0%, rgba(30, 16, 8, 0.96) 58%, rgba(18, 9, 4, 0.98) 100%);
  box-shadow:
    inset 0 0 0 1px rgba(255, 217, 112, 0.12),
    inset 0 0 26px rgba(0, 0, 0, 0.5);
}

.game-card__aura {
  position: absolute;
  inset: -8% -4% -12%;
  border-radius: 50%;
  background: radial-gradient(ellipse at 50% 55%, var(--frame-glow) 0%, transparent 70%);
  opacity: 0;
  filter: blur(14px);
  transition: opacity 0.3s ease;
  pointer-events: none;
  z-index: -1;
}

.game-card:hover .game-card__aura,
.game-card.is-active .game-card__aura {
  opacity: 0.85;
}

.game-card__corner {
  position: absolute;
  z-index: 3;
  font-size: 10px;
  line-height: 1;
  color: rgba(255, 236, 170, 0.4);
  pointer-events: none;
  transition: color 0.25s ease;
}
.game-card__corner.tl { top: 4px; left: 6px; }
.game-card__corner.tr { top: 4px; right: 6px; transform: rotate(90deg); }
.game-card__corner.bl { bottom: 4px; left: 6px; transform: rotate(-90deg); }
.game-card__corner.br { bottom: 4px; right: 6px; transform: rotate(180deg); }

.game-card:hover .game-card__corner,
.game-card.is-active .game-card__corner {
  color: rgba(255, 246, 210, 0.8);
}

.game-card__foil {
  position: absolute;
  inset: 0;
  z-index: 4;
  background: linear-gradient(
    115deg,
    transparent 30%,
    rgba(255, 246, 210, 0.14) 46%,
    transparent 62%
  );
  transform: translateX(-130%);
  pointer-events: none;
}

.game-card:hover .game-card__foil {
  animation: game-card-sheen 2.8s ease-in-out infinite;
}

@keyframes game-card-sheen {
  0%, 55% { transform: translateX(-130%); }
  90%, 100% { transform: translateX(130%); }
}

@media (prefers-reduced-motion: reduce) {
  .game-card__frame,
  .game-card__aura {
    transition: none;
  }
  .game-card:hover .game-card__foil {
    animation: none;
  }
}
</style>
