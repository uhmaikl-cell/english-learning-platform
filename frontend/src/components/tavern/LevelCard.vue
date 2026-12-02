<template>
  <button
    ref="cardEl"
    type="button"
    class="hs-card level-card group relative snap-center text-left focus:outline-none"
    :class="[`rarity-${rarity}`, { 'is-active': active, 'is-locked': locked, 'is-hovered': isHovered }]"
    :style="cardStyle"
    :aria-pressed="active"
    :aria-label="`Колода ${level.code} — ${level.name}${active ? ', выбрана' : ''}${locked ? ', запечатана' : ''}`"
    @click="handleClick"
    @mousemove="handleMove"
    @mouseleave="resetTilt"
    @focus="handleFocus"
    @blur="resetTilt"
  >
    <!-- Тёплая аура под картой -->
    <span class="hs-card__aura" aria-hidden="true"></span>

    <span class="hs-card__frame">
      <span class="hs-card__frame-inner">
        <!-- Угловые флероны -->
        <span class="hs-corner tl" aria-hidden="true">❧</span>
        <span class="hs-corner tr" aria-hidden="true">❧</span>
        <span class="hs-corner bl" aria-hidden="true">❧</span>
        <span class="hs-corner br" aria-hidden="true">❧</span>

        <!-- Драконьи элементы легендарной рамки -->
        <template v-if="isLegendary">
          <span class="hs-dragon hs-dragon--left" aria-hidden="true">🐉</span>
          <span class="hs-dragon hs-dragon--right" aria-hidden="true">🐉</span>
        </template>

        <!-- Арочное окно иллюстрации -->
        <span class="hs-portrait">
          <span class="hs-portrait__sky" aria-hidden="true"></span>
          <span class="hs-portrait__rays" aria-hidden="true"></span>
          <span class="hs-portrait__sigil">{{ level.icon }}</span>
          <span class="hs-portrait__floor" aria-hidden="true"></span>
          <span class="hs-portrait__arch" aria-hidden="true"></span>

          <!-- Медальон-кристалл уровня -->
          <span class="hs-mana-gem" :title="`Уровень ${level.code}`">
            <span class="hs-mana-gem__facet" aria-hidden="true"></span>
            <span class="hs-mana-gem__code">{{ level.code }}</span>
          </span>

          <span class="hs-rarity">{{ rarityLabel }}</span>
        </span>

        <!-- Изогнутая лента с названием локации -->
        <span class="hs-ribbon">
          <span class="hs-ribbon__fold hs-ribbon__fold--left" aria-hidden="true"></span>
          <span class="hs-ribbon__text">{{ level.name }}</span>
          <span class="hs-ribbon__fold hs-ribbon__fold--right" aria-hidden="true"></span>
        </span>

        <!-- Пергаментная панель описания -->
        <span class="hs-body">
          <span class="hs-body__eyebrow">{{ level.badge }}</span>
          <span class="hs-body__desc">{{ level.subtitle }}</span>

          <span class="hs-progress">
            <span class="hs-progress__label">
              <span>Освоено</span>
              <span class="hs-progress__value">{{ progressPercent }}%</span>
            </span>
            <span class="hs-progress__track">
              <span class="hs-progress__fill" :style="{ width: `${progressPercent}%` }"></span>
            </span>
          </span>

          <span class="hs-stats">
            <span class="hs-stat hs-stat--lessons" :title="`Уроков в колоде: ${totalLessons}`">
              <span class="hs-stat__icon" aria-hidden="true">📜</span>
              <span class="hs-stat__value">{{ totalLessons }}</span>
            </span>
            <span class="hs-stat hs-stat--xp" :title="`Награда: ${xpReward} XP`">
              <span class="hs-stat__icon" aria-hidden="true">✦</span>
              <span class="hs-stat__value">{{ xpReward }}</span>
            </span>
          </span>
        </span>

        <!-- Кованый замок для закрытого уровня -->
        <span v-if="locked" class="hs-lock" aria-hidden="true">
          <span class="hs-lock__shade"></span>
          <span class="hs-lock__shackle"></span>
          <span class="hs-lock__body"><span class="hs-lock__keyhole"></span></span>
          <span class="hs-lock__label">Запечатано</span>
        </span>

        <!-- Голографический блик и фольга -->
        <span class="hs-card__foil" aria-hidden="true"></span>
        <span class="hs-card__shine" aria-hidden="true"></span>
        <span class="hs-card__edge-glow" aria-hidden="true"></span>

        <span v-if="active" class="hs-card__mark">ВЫБРАНО</span>
      </span>
    </span>
  </button>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  level: { type: Object, required: true },
  active: { type: Boolean, default: false },
  index: { type: Number, default: 0 },
  locked: { type: Boolean, default: false },
  progressPercent: { type: Number, default: 0 }
})

const emit = defineEmits(['select', 'locked'])

const cardEl = ref(null)
const isHovered = ref(false)
const tilt = ref({ rx: 0, ry: 0, gx: 50, gy: 50 })

const RARITY_BY_CODE = {
  A1: 'common',
  A2: 'uncommon',
  B1: 'rare',
  B2: 'epic',
  C1: 'legendary',
  C2: 'mythic'
}

const RARITY_LABEL = {
  common: 'Common',
  uncommon: 'Uncommon',
  rare: 'Rare',
  epic: 'Epic',
  legendary: 'Legendary',
  mythic: 'Mythic'
}

const rarity = computed(() => props.level.rarity || RARITY_BY_CODE[props.level.code] || 'common')
const rarityLabel = computed(() => RARITY_LABEL[rarity.value] || 'Common')
const isLegendary = computed(() => ['legendary', 'mythic'].includes(rarity.value))

// Лёгкий разброс наклона: колода выглядит разложенной рукой крупье.
const restTilt = computed(() => [-2.2, 1.6, -1.1, 1.9, -1.5, 1.2][props.index % 6])

const totalLessons = computed(() => props.level.totalLessons ?? 0)
const xpReward = computed(() => props.level.xpReward || props.level.xp || (totalLessons.value || 10) * 100)
const progressPercent = computed(() => {
  const own = Number(props.level.progressPercent ?? props.level.progress ?? 0)
  const value = props.active ? Math.max(own, Number(props.progressPercent) || 0) : own
  return Math.max(0, Math.min(100, Math.round(value)))
})

const cardStyle = computed(() => ({
  '--rx': `${tilt.value.rx}deg`,
  '--ry': `${tilt.value.ry}deg`,
  '--gx': `${tilt.value.gx}%`,
  '--gy': `${tilt.value.gy}%`,
  '--rest': `${restTilt.value}deg`,
  '--foil': isHovered.value ? 1 : 0
}))

function handleMove(event) {
  if (typeof window !== 'undefined' && !window.matchMedia('(hover: hover)').matches) return
  const el = cardEl.value
  if (!el) return
  const rect = el.getBoundingClientRect()
  const px = Math.min(1, Math.max(0, (event.clientX - rect.left) / rect.width))
  const py = Math.min(1, Math.max(0, (event.clientY - rect.top) / rect.height))
  tilt.value = {
    rx: (0.5 - py) * 15,
    ry: (px - 0.5) * 18,
    gx: px * 100,
    gy: py * 100
  }
  isHovered.value = true
}

function resetTilt() {
  tilt.value = { rx: 0, ry: 0, gx: 50, gy: 50 }
  isHovered.value = false
}

function handleFocus() {
  if (typeof window !== 'undefined' && window.matchMedia('(hover: hover)').matches) return
  isHovered.value = true
}

function handleClick() {
  if (props.locked) {
    emit('locked', props.level)
    return
  }
  emit('select', props.level.id)
}
</script>

<style scoped>
/* ═══════════════════════════════════════════════════════════════════
   КАРТА В СТИЛЕ HEARTHSTONE
   Арочный портрет, кристалл маны, лента, пергамент и нижние медальоны.
   ═══════════════════════════════════════════════════════════════════ */
.hs-card {
  width: clamp(112px, 11.2vw, 142px);
  flex: 0 0 auto;
  aspect-ratio: 0.59;
  perspective: 1000px;
  -webkit-tap-highlight-color: transparent;
  touch-action: manipulation;
  outline: none;
}

/* На десктопе колода делит доступную ширину: все 6 карт видны разом,
   а не обрезаются правым краем стойки. На узких экранах — свайп. */
@media (min-width: 900px) {
  .hs-card {
    width: auto;
    min-width: 0;
    max-width: 142px;
    flex: 1 1 0;
  }
}

/* ── Редкости ───────────────────────────────────────────────────── */
.rarity-common {
  --frame-1: #e2b374;
  --frame-2: #9a5a27;
  --frame-3: #5a2d10;
  --frame-glow: rgba(226, 179, 116, 0.5);
  --portrait-1: #f6d9a4;
  --portrait-2: #c9884a;
  --portrait-3: #7a3f1a;
  --gem-1: #bfe4ff;
  --gem-2: #3b82c4;
  --gem-3: #12355c;
  --ribbon-1: #ffeab8;
  --ribbon-2: #e0aa52;
  --ink: #4a2609;
}

.rarity-uncommon {
  --frame-1: #cfe9d7;
  --frame-2: #4f9a72;
  --frame-3: #1d4733;
  --frame-glow: rgba(110, 231, 183, 0.45);
  --portrait-1: #d8f7e2;
  --portrait-2: #5fb98a;
  --portrait-3: #1f5c41;
  --gem-1: #d8fff0;
  --gem-2: #34a37a;
  --gem-3: #0f3f31;
  --ribbon-1: #e8fff0;
  --ribbon-2: #8bd3ad;
  --ink: #143d2b;
}

.rarity-rare {
  --frame-1: #bcdcff;
  --frame-2: #3b7cc4;
  --frame-3: #13305a;
  --frame-glow: rgba(96, 165, 250, 0.55);
  --portrait-1: #d7ecff;
  --portrait-2: #4f93d8;
  --portrait-3: #123e73;
  --gem-1: #d8f0ff;
  --gem-2: #2f7fd4;
  --gem-3: #0d2f59;
  --ribbon-1: #e4f3ff;
  --ribbon-2: #8cc4ef;
  --ink: #10345a;
}

.rarity-epic {
  --frame-1: #e3c6ff;
  --frame-2: #8b44c9;
  --frame-3: #38105f;
  --frame-glow: rgba(192, 132, 252, 0.6);
  --portrait-1: #f0ddff;
  --portrait-2: #a35fe0;
  --portrait-3: #48177a;
  --gem-1: #f0d9ff;
  --gem-2: #9b4fe0;
  --gem-3: #3b1163;
  --ribbon-1: #f4e6ff;
  --ribbon-2: #c08ce8;
  --ink: #2f0f4d;
}

.rarity-legendary {
  --frame-1: #fff3be;
  --frame-2: #e0a12a;
  --frame-3: #8f3a0d;
  --frame-glow: rgba(253, 186, 36, 0.78);
  --portrait-1: #ffe9a8;
  --portrait-2: #e6762a;
  --portrait-3: #8c1c12;
  --gem-1: #fff6cf;
  --gem-2: #f0a726;
  --gem-3: #9a4a05;
  --ribbon-1: #fff3c4;
  --ribbon-2: #e9b23f;
  --ink: #4d2005;
}

.rarity-mythic {
  --frame-1: #fffbe0;
  --frame-2: #ffd970;
  --frame-3: #b45309;
  --frame-glow: rgba(255, 217, 112, 0.95);
  --portrait-1: #fffbe8;
  --portrait-2: #ffd970;
  --portrait-3: #a84e08;
  --gem-1: #fffdf0;
  --gem-2: #ffd24a;
  --gem-3: #a85406;
  --ribbon-1: #fffbe0;
  --ribbon-2: #ffd970;
  --ink: #512300;
}

/* ── Корпус ─────────────────────────────────────────────────────── */
.hs-card__frame {
  position: absolute;
  inset: 0;
  display: block;
  padding: 3px;
  border-radius: 13px;
  background:
    linear-gradient(160deg, var(--frame-1) 0%, var(--frame-2) 38%, var(--frame-3) 72%, var(--frame-2) 100%);
  box-shadow:
    0 18px 30px -14px rgba(0, 0, 0, 0.85),
    0 0 0 1px rgba(30, 14, 4, 0.65),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
  transform:
    rotateZ(var(--rest, 0deg))
    rotateX(var(--rx, 0deg))
    rotateY(var(--ry, 0deg))
    translateY(0)
    scale(1);
  transform-style: preserve-3d;
  transition:
    transform 0.22s cubic-bezier(0.16, 1, 0.3, 1),
    box-shadow 0.28s ease,
    filter 0.28s ease;
  will-change: transform;
}

.hs-card.is-hovered .hs-card__frame,
.hs-card:focus-visible .hs-card__frame {
  transform:
    rotateZ(0deg)
    rotateX(var(--rx, 0deg))
    rotateY(var(--ry, 0deg))
    translateY(-10px)
    scale(1.04);
  box-shadow:
    0 30px 50px -18px rgba(0, 0, 0, 0.9),
    0 0 0 1px rgba(255, 236, 170, 0.55),
    0 0 34px -4px var(--frame-glow),
    inset 0 1px 0 rgba(255, 255, 255, 0.65);
  filter: brightness(1.06) saturate(1.06);
}

.hs-card.is-active .hs-card__frame {
  box-shadow:
    0 24px 44px -16px rgba(0, 0, 0, 0.9),
    0 0 0 2px rgba(255, 236, 170, 0.6),
    0 0 38px -2px rgba(255, 191, 36, 0.75),
    0 0 72px -18px rgba(255, 217, 112, 0.7),
    inset 0 1px 0 rgba(255, 255, 255, 0.7);
  animation: active-pulse 3.2s ease-in-out infinite;
}

.rarity-mythic .hs-card__frame {
  background:
    linear-gradient(120deg, #fffbe0, #ffd970 20%, #fff8d2 34%, #f0a726 52%, #fffbe0 68%, #c2690b 84%, #fff4c4 100%);
  background-size: 260% 260%;
  animation: mythic-flow 5s linear infinite;
}

.rarity-legendary .hs-card__frame::after,
.rarity-mythic .hs-card__frame::after {
  content: '';
  position: absolute;
  inset: -5px;
  border-radius: 17px;
  background: radial-gradient(ellipse at 50% 45%, var(--frame-glow) 0%, transparent 68%);
  filter: blur(10px);
  opacity: 0.6;
  z-index: -1;
  pointer-events: none;
}

.hs-card__frame-inner {
  position: relative;
  display: flex;
  height: 100%;
  width: 100%;
  flex-direction: column;
  overflow: hidden;
  border-radius: 10px;
  background:
    linear-gradient(180deg, #3a1d0b 0%, #251207 40%, #180b04 100%);
  box-shadow:
    inset 0 0 0 1px rgba(20, 8, 2, 0.9),
    inset 0 0 22px rgba(0, 0, 0, 0.55);
  transform: translateZ(0.01px);
}

.hs-card__aura {
  position: absolute;
  inset: 12% -18% -16%;
  border-radius: 50%;
  background: radial-gradient(ellipse at 50% 60%, var(--frame-glow) 0%, transparent 68%);
  opacity: 0;
  filter: blur(14px);
  transition: opacity 0.32s ease;
  pointer-events: none;
  z-index: -2;
}

.hs-card.is-hovered .hs-card__aura,
.hs-card.is-active .hs-card__aura {
  opacity: 0.85;
}

/* ── Уголки ─────────────────────────────────────────────────────── */
.hs-corner {
  position: absolute;
  z-index: 7;
  font-size: 8px;
  line-height: 1;
  color: rgba(255, 236, 170, 0.55);
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.8);
  pointer-events: none;
}
.hs-corner.tl { top: 3px; left: 4px; }
.hs-corner.tr { top: 3px; right: 4px; transform: rotate(90deg); }
.hs-corner.bl { bottom: 4px; left: 4px; transform: rotate(-90deg); }
.hs-corner.br { bottom: 4px; right: 4px; transform: rotate(180deg); }

.hs-dragon {
  position: absolute;
  z-index: 8;
  font-size: 13px;
  line-height: 1;
  filter: drop-shadow(0 0 6px rgba(255, 217, 112, 0.9));
  pointer-events: none;
}
.hs-dragon--left { left: -1px; top: 29%; transform: rotate(-18deg); }
.hs-dragon--right { right: -1px; top: 29%; transform: rotate(18deg) scaleX(-1); }

/* ── Арочный портрет ────────────────────────────────────────────── */
.hs-portrait {
  position: relative;
  display: block;
  height: 47%;
  margin: 3px 3px 0;
  border-radius: 46% 46% 7px 7px / 26% 26% 7px 7px;
  overflow: hidden;
  background:
    radial-gradient(ellipse at 50% 18%, rgba(255, 255, 255, 0.55) 0%, transparent 55%),
    linear-gradient(180deg, var(--portrait-1) 0%, var(--portrait-2) 48%, var(--portrait-3) 100%);
  box-shadow:
    inset 0 0 0 1px rgba(255, 250, 220, 0.35),
    inset 0 0 22px rgba(60, 22, 6, 0.3);
  flex-shrink: 0;
}

.hs-portrait__sky {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 72% 22%, rgba(255, 255, 255, 0.55) 0 8%, transparent 9%),
    radial-gradient(circle at 25% 30%, rgba(255, 255, 255, 0.3) 0 5%, transparent 6%);
  opacity: 0.75;
}

.hs-portrait__rays {
  position: absolute;
  inset: -30%;
  background: repeating-conic-gradient(from 0deg at 50% 70%, rgba(255, 255, 255, 0.18) 0deg 7deg, transparent 7deg 20deg);
  opacity: 0.75;
  animation: rays-turn 34s linear infinite;
}

.hs-portrait__sigil {
  position: absolute;
  left: 50%;
  top: 45%;
  transform: translate(-50%, -50%);
  font-size: clamp(26px, 3.4vw, 38px);
  line-height: 1;
  filter:
    drop-shadow(0 4px 8px rgba(40, 16, 4, 0.55))
    drop-shadow(0 0 12px rgba(255, 246, 200, 0.7));
  transition: transform 0.32s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.hs-card.is-hovered .hs-portrait__sigil {
  transform: translate(-50%, -54%) scale(1.12);
}

.hs-portrait__floor {
  position: absolute;
  left: 50%;
  bottom: -18%;
  width: 130%;
  height: 46%;
  transform: translateX(-50%);
  border-radius: 50%;
  background: radial-gradient(ellipse at 50% 30%, rgba(255, 255, 255, 0.42) 0%, rgba(60, 22, 6, 0.3) 55%, transparent 72%);
}

.hs-portrait__arch {
  position: absolute;
  inset: 3px;
  border-radius: inherit;
  border: 1px solid rgba(255, 250, 220, 0.35);
  box-shadow:
    inset 0 2px 10px rgba(255, 255, 255, 0.35),
    inset 0 -8px 14px rgba(60, 22, 6, 0.25);
  pointer-events: none;
}

/* ── Кристалл маны ──────────────────────────────────────────────── */
.hs-mana-gem {
  position: absolute;
  left: 4px;
  top: 4px;
  z-index: 6;
  display: flex;
  height: clamp(27px, 3.5vw, 34px);
  width: clamp(27px, 3.5vw, 34px);
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  border: 2px solid rgba(255, 246, 200, 0.9);
  background:
    radial-gradient(circle at 35% 28%, var(--gem-1) 0%, var(--gem-2) 45%, var(--gem-3) 100%);
  box-shadow:
    0 4px 10px rgba(0, 0, 0, 0.55),
    inset 0 1px 3px rgba(255, 255, 255, 0.8),
    0 0 14px -2px var(--gem-2);
  transform: rotate(-6deg);
}

.hs-mana-gem__facet {
  position: absolute;
  inset: 3px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.45);
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.45) 0%, transparent 45%);
}

.hs-mana-gem__code {
  position: relative;
  z-index: 1;
  font-family: 'Cinzel', serif;
  font-size: clamp(10px, 1.25vw, 13px);
  font-weight: 900;
  line-height: 1;
  color: #fffdf5;
  text-shadow:
    0 1px 0 rgba(0, 0, 0, 0.65),
    0 0 6px rgba(0, 0, 0, 0.5);
}

.hs-rarity {
  position: absolute;
  right: 4px;
  bottom: 5px;
  z-index: 5;
  border-radius: 999px;
  border: 1px solid rgba(255, 250, 220, 0.55);
  background: rgba(30, 14, 4, 0.58);
  padding: 1px 5px;
  font-size: 5.5px;
  font-weight: 900;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #fff6d2;
  backdrop-filter: blur(2px);
}

/* ── Лента с названием ──────────────────────────────────────────── */
.hs-ribbon {
  position: relative;
  z-index: 6;
  display: flex;
  min-height: 22px;
  align-items: center;
  justify-content: center;
  margin: -12px 1px 0;
  border-top: 1px solid rgba(255, 250, 220, 0.7);
  border-bottom: 1px solid rgba(90, 40, 10, 0.7);
  background:
    linear-gradient(180deg, var(--ribbon-1) 0%, var(--ribbon-2) 100%);
  clip-path: polygon(0 18%, 5% 0, 95% 0, 100% 18%, 100% 82%, 95% 100%, 5% 100%, 0 82%);
  padding: 3px 10px;
  box-shadow:
    0 4px 8px rgba(40, 16, 4, 0.45),
    inset 0 1px 0 rgba(255, 255, 255, 0.65);
}

.hs-ribbon__text {
  overflow: hidden;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  font-family: 'Cinzel', serif;
  font-size: clamp(7.5px, 0.92vw, 10px);
  font-weight: 900;
  line-height: 1.04;
  letter-spacing: 0.02em;
  text-align: center;
  color: var(--ink);
  text-shadow: 0 1px 0 rgba(255, 255, 255, 0.45);
}

.hs-ribbon__fold {
  position: absolute;
  top: 0;
  width: 8px;
  height: 100%;
  background: linear-gradient(180deg, var(--ribbon-2) 0%, var(--frame-3) 100%);
  opacity: 0.6;
}
.hs-ribbon__fold--left { left: 0; clip-path: polygon(0 0, 100% 18%, 100% 82%, 0 100%); }
.hs-ribbon__fold--right { right: 0; clip-path: polygon(0 18%, 100% 0, 100% 100%, 0 82%); }

/* ── Пергаментная панель ────────────────────────────────────────── */
.hs-body {
  position: relative;
  z-index: 4;
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 3px;
  margin: 3px 3px 3px;
  border-radius: 5px 5px 8px 8px;
  border: 1px solid rgba(120, 70, 26, 0.55);
  background:
    radial-gradient(ellipse at 20% 0%, rgba(255, 255, 255, 0.55), transparent 55%),
    linear-gradient(180deg, #fbf1d6 0%, #f3e2b9 55%, #e8cf9c 100%);
  padding: 4px 5px 4px;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.8),
    inset 0 -6px 10px rgba(120, 70, 26, 0.12);
  overflow: hidden;
}

.hs-body__eyebrow {
  display: block;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  font-size: 5.8px;
  font-weight: 900;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #9a641f;
}

.hs-body__desc {
  display: -webkit-box;
  overflow: hidden;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  font-size: clamp(6.8px, 0.82vw, 9px);
  font-weight: 600;
  line-height: 1.18;
  color: #54351a;
}

.hs-progress {
  display: block;
  margin-top: auto;
}

.hs-progress__label {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 5.5px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #8a5a21;
}

.hs-progress__value {
  color: #a05a10;
  font-variant-numeric: tabular-nums;
}

.hs-progress__track {
  display: block;
  height: 5px;
  margin-top: 1px;
  border-radius: 999px;
  border: 1px solid rgba(120, 70, 26, 0.55);
  background: rgba(84, 48, 16, 0.28);
  padding: 1px;
  box-shadow: inset 0 1px 2px rgba(60, 30, 8, 0.4);
}

.hs-progress__fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #b45309, #f59e0b 45%, #ffd970 100%);
  box-shadow: 0 0 6px rgba(245, 158, 11, 0.8);
  transition: width 0.7s cubic-bezier(0.16, 1, 0.3, 1);
}

.hs-stats {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 1px;
}

.hs-stat {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  min-width: 26px;
  height: 18px;
  justify-content: center;
  border-radius: 999px;
  border: 1px solid rgba(80, 42, 12, 0.6);
  padding: 0 4px;
  font-size: clamp(7px, 0.8vw, 9px);
  font-weight: 900;
  color: #fff8df;
  box-shadow:
    0 2px 5px rgba(60, 28, 8, 0.45),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
}

.hs-stat--lessons {
  background: radial-gradient(circle at 35% 30%, #7fc4ff 0%, #2f6fb2 55%, #153a63 100%);
}

.hs-stat--xp {
  background: radial-gradient(circle at 35% 30%, #ffb4a2 0%, #d9382a 55%, #7a150e 100%);
}

.hs-stat__icon {
  font-size: 7px;
  line-height: 1;
  opacity: 0.95;
}

.hs-stat__value {
  font-variant-numeric: tabular-nums;
  text-shadow: 0 1px 1px rgba(0, 0, 0, 0.55);
}

/* ── Кованый замок ──────────────────────────────────────────────── */
.hs-lock {
  position: absolute;
  left: 3px;
  right: 3px;
  bottom: 3px;
  z-index: 9;
  height: 52%;
  border-radius: 0 0 8px 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}

.hs-lock__shade {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(20, 9, 3, 0) 0%, rgba(20, 9, 3, 0.35) 40%, rgba(20, 9, 3, 0.65) 100%);
  border-radius: inherit;
}

.hs-lock__shackle {
  position: absolute;
  top: 16%;
  left: 50%;
  width: 24px;
  height: 24px;
  transform: translateX(-50%);
  border: 3px solid #e8c98d;
  border-bottom: 0;
  border-radius: 14px 14px 0 0;
  box-shadow: 0 0 6px rgba(0, 0, 0, 0.6), inset 0 1px 1px rgba(255, 255, 255, 0.5);
}

.hs-lock__body {
  position: absolute;
  top: 33%;
  left: 50%;
  width: 38px;
  height: 32px;
  transform: translateX(-50%);
  border-radius: 5px;
  border: 1px solid rgba(60, 28, 8, 0.8);
  background:
    linear-gradient(160deg, #d9b578 0%, #9c6a30 45%, #5a3410 100%);
  box-shadow:
    0 6px 12px rgba(0, 0, 0, 0.6),
    inset 0 1px 0 rgba(255, 255, 255, 0.55),
    inset 0 -4px 6px rgba(40, 16, 4, 0.4);
}

.hs-lock__keyhole {
  position: absolute;
  left: 50%;
  top: 38%;
  width: 6px;
  height: 10px;
  transform: translateX(-50%);
  border-radius: 50% 50% 2px 2px;
  background: #2a1305;
  box-shadow: 0 0 2px rgba(0, 0, 0, 0.8);
}

.hs-lock__label {
  position: absolute;
  bottom: 8%;
  left: 50%;
  transform: translateX(-50%);
  white-space: nowrap;
  border-radius: 999px;
  border: 1px solid rgba(255, 236, 170, 0.4);
  background: rgba(24, 11, 4, 0.72);
  padding: 1px 6px;
  font-size: 6px;
  font-weight: 900;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #ffe9b0;
}

/* ── Фольга, блик и свечение ────────────────────────────────────── */
.hs-card__foil {
  position: absolute;
  inset: 0;
  z-index: 10;
  border-radius: 10px;
  background:
    radial-gradient(circle at var(--gx, 50%) var(--gy, 50%), rgba(255, 255, 255, 0.62) 0%, rgba(255, 231, 160, 0.3) 16%, transparent 44%),
    linear-gradient(115deg, transparent 32%, rgba(255, 255, 255, 0.28) 46%, transparent 60%);
  mix-blend-mode: screen;
  opacity: var(--foil, 0);
  transition: opacity 0.2s ease;
  pointer-events: none;
}

.hs-card__shine {
  position: absolute;
  inset: 0;
  z-index: 11;
  border-radius: 10px;
  overflow: hidden;
  pointer-events: none;
}

.hs-card__shine::before {
  content: '';
  position: absolute;
  top: -30%;
  bottom: -30%;
  left: -80%;
  width: 52%;
  transform: rotate(16deg);
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.55), transparent);
  opacity: 0;
}

.hs-card.is-hovered .hs-card__shine::before,
.hs-card.is-active .hs-card__shine::before {
  animation: foil-sweep 2.8s ease-in-out infinite;
}

.hs-card__edge-glow {
  position: absolute;
  inset: 0;
  z-index: 12;
  border-radius: 10px;
  box-shadow: inset 0 0 0 1px rgba(255, 236, 170, 0.3);
  pointer-events: none;
}

.hs-card__mark {
  position: absolute;
  left: 50%;
  top: -1px;
  z-index: 14;
  transform: translate(-50%, -50%);
  border-radius: 999px;
  border: 1px solid rgba(120, 53, 15, 0.65);
  background: linear-gradient(180deg, #fff3c4, #f5b942 55%, #d97706);
  padding: 2px 8px;
  font-size: 6px;
  font-weight: 900;
  letter-spacing: 0.14em;
  color: #3b1a04;
  box-shadow:
    0 4px 12px rgba(0, 0, 0, 0.55),
    0 0 14px rgba(255, 217, 112, 0.8);
  white-space: nowrap;
}

/* ── Анимации ───────────────────────────────────────────────────── */
@keyframes active-pulse {
  0%, 100% { filter: brightness(1); }
  50% { filter: brightness(1.07); }
}

@keyframes mythic-flow {
  0% { background-position: 0% 50%; }
  100% { background-position: 260% 50%; }
}

@keyframes rays-turn {
  to { transform: rotate(360deg); }
}

@keyframes foil-sweep {
  0% { left: -80%; opacity: 0; }
  18% { opacity: 0.9; }
  60% { left: 130%; opacity: 0.6; }
  100% { left: 130%; opacity: 0; }
}

@media (prefers-reduced-motion: reduce) {
  .hs-card__frame,
  .hs-card__aura,
  .hs-card__foil,
  .hs-progress__fill {
    transition: none !important;
  }
  .hs-card.is-active .hs-card__frame,
  .rarity-mythic .hs-card__frame,
  .hs-portrait__rays,
  .hs-card__shine::before {
    animation: none !important;
  }
}
</style>
