<template>
  <div
    ref="cardRef"
    class="tarot-card-root"
    :class="[
      `frame-${rarityTheme}`,
      `mode-${mode}`,
      {
        'is-boss': isBoss,
        'is-completed': isCompleted,
        'is-locked': isLocked,
        'card-correct': isCorrect,
        'card-wrong': isWrong
      }
    ]"
    :style="combinedCardStyle"
    @mousemove="handleMouseMove"
    @mouseleave="handleMouseLeave"
    @click="handleClick"
  >
    <!-- Specular Glare / Sheen Overlay -->
    <div class="card-glare-overlay" :style="glareStyle"></div>

    <!-- ══════════════════════════════════════════════
         BOSS OVERLAYS: CHAINS & SKULL CREST
         ══════════════════════════════════════════════ -->
    <div v-if="isBoss" class="boss-chains-overlay">
      <div class="boss-chain chain-top-left">⛓️</div>
      <div class="boss-chain chain-top-right">⛓️</div>
      <div class="boss-skull-crest">💀</div>
    </div>

    <!-- ══════════════════════════════════════════════
         AUTHENTIC RIDER-WAITE DOUBLE ENGRAVING BORDER
         ══════════════════════════════════════════════ -->
    <div class="tarot-double-frame">
      <!-- Outer vintage corner rosettes / fleurons -->
      <div class="tarot-fleuron f-tl">❖</div>
      <div class="tarot-fleuron f-tr">❖</div>
      <div class="tarot-fleuron f-bl">❖</div>
      <div class="tarot-fleuron f-br">❖</div>

      <!-- Heavy Yellowed Parchment Sheet -->
      <div class="tarot-parchment-sheet">
        <!-- Parchment fiber grain and aging vignette -->
        <div class="parchment-texture-overlay"></div>

        <!-- ══════════════════════════════════════════════
             CASE 1: DECK MODE (6 ГЛАВНЫХ КОЛОД ТАРО)
             ══════════════════════════════════════════════ -->
        <div v-if="mode === 'deck'" class="tarot-layout-deck">
          <!-- Top Roman Numeral Header -->
          <div class="tarot-header-row">
            <span class="tarot-arcana-num">{{ deckNumeral }}</span>
            <span class="tarot-crown-sigil">{{ rarityIcon }}</span>
          </div>

          <!-- Woodcut Engraving Frame -->
          <div class="tarot-woodcut-box">
            <div class="woodcut-line-hatch"></div>
            <div class="woodcut-inner-circle">
              <span class="woodcut-deck-emoji">{{ deckEmoji }}</span>
            </div>
            <div class="tarot-level-tab">{{ level }}</div>
          </div>

          <!-- Deck Titles & Lore -->
          <div class="tarot-deck-meta">
            <h3 class="tarot-deck-title">{{ title }}</h3>
            <p class="tarot-deck-lore">{{ description }}</p>
          </div>

          <!-- Bottom Plaque ("THE DECK") -->
          <div class="tarot-nameplate-banner">
            <div class="tarot-nameplate-text">ARCANA {{ level }}</div>
            <div class="tarot-cards-count">
              <span>{{ completedCount }}/{{ totalCount || 10 }} карт</span>
              <span v-if="isLocked" class="lock-indicator">🔒</span>
            </div>
          </div>
        </div>

        <!-- ══════════════════════════════════════════════
             CASE 2: LESSON MODE (РАСКЛАДКА 10 КАРТ ТАРО)
             ══════════════════════════════════════════════ -->
        <div v-else-if="mode === 'lesson' && !isBoss" class="tarot-layout-lesson">
          <!-- Top Row: Roman Numeral & Seal -->
          <div class="tarot-header-row">
            <span class="tarot-arcana-num">{{ romanNumeral }}</span>
            <span v-if="isCompleted" class="tarot-mastered-seal" title="Урок пройден">✓</span>
            <span v-else-if="isLocked" class="tarot-locked-seal">🔒</span>
            <span v-else class="tarot-crown-sigil">⚜</span>
          </div>

          <!-- Woodcut Lesson Engraving -->
          <div class="tarot-woodcut-box lesson-woodcut">
            <div class="woodcut-line-hatch"></div>
            <span class="tarot-antique-glyph">{{ lessonGlyph }}</span>
            <div v-if="isCompleted" class="wax-stamp-completed">ОСВОЕНО</div>
          </div>

          <!-- Lesson Meta -->
          <div class="tarot-lesson-meta">
            <h4 class="tarot-lesson-name">{{ title }}</h4>
            <div class="tarot-lesson-stats">{{ questionsCount }} испытания • +{{ xpReward }} XP</div>
          </div>

          <!-- Bottom Nameplate ("THE FOOL" / "THE MAGICIAN" STYLE) -->
          <div class="tarot-nameplate-banner lesson-nameplate">
            <div class="tarot-nameplate-text">{{ tarotBannerTitle }}</div>
          </div>
        </div>

        <!-- ══════════════════════════════════════════════
             CASE 3: BOSS MODE (11-Я КАРТА БОССА С ЦЕПЯМИ)
             ══════════════════════════════════════════════ -->
        <div v-else-if="isBoss" class="tarot-layout-boss">
          <div class="tarot-header-row boss-header">
            <span class="tarot-arcana-num">XIII</span>
            <span class="boss-skull-badge">☠️</span>
          </div>

          <div class="tarot-woodcut-box boss-woodcut">
            <div class="boss-vortex-glow"></div>
            <span class="boss-creature-symbol">{{ bossEmoji || '👹' }}</span>
            <div class="boss-hardcore-tag">ХАРДКОР БОСС</div>
          </div>

          <div class="tarot-boss-meta">
            <h3 class="boss-name-text">{{ title || 'Владыка Ранга' }}</h3>
            <p class="boss-meta-desc">3 раунда на время • Реликвия</p>
          </div>

          <div class="tarot-nameplate-banner boss-nameplate">
            <div class="tarot-nameplate-text boss-title">THE LORD OF SHADOWS</div>
          </div>
        </div>

        <!-- ══════════════════════════════════════════════
             CASE 4: QUESTION RUNNER MODE
             ══════════════════════════════════════════════ -->
        <div v-else class="tarot-layout-question">
          <div class="tarot-header-row">
            <span class="tarot-arcana-num">Q</span>
            <span class="tarot-crown-sigil">+{{ xpReward }} XP</span>
          </div>
          <div class="tarot-question-prompt">{{ promptText }}</div>
          <div class="tarot-question-slot">
            <slot></slot>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  mode: { type: String, default: 'lesson' },
  level: { type: String, default: 'A1' },
  rarity: { type: String, default: 'wood' },
  title: { type: String, default: 'Карта Таро' },
  description: { type: String, default: '' },
  orderIndex: { type: [Number, String], default: 1 },
  tarotName: { type: String, default: '' },
  tarotNumeral: { type: String, default: '' },
  completedCount: { type: Number, default: 0 },
  totalCount: { type: Number, default: 10 },
  questionsCount: { type: Number, default: 3 },
  xpReward: { type: Number, default: 80 },
  isCompleted: { type: Boolean, default: false },
  isLocked: { type: Boolean, default: false },
  isBoss: { type: Boolean, default: false },
  bossEmoji: { type: String, default: '👹' },
  isCorrect: { type: Boolean, default: false },
  isWrong: { type: Boolean, default: false },
  promptText: { type: String, default: '' },
  animIndex: { type: Number, default: 0 }
})

const emit = defineEmits(['click'])

// ── 3D Cursor Tilt Interaction ─────────────────────────────────
const cardRef = ref(null)
const rotX = ref(0)
const rotY = ref(0)
const isHovered = ref(false)
const glareX = ref(50)
const glareY = ref(50)
const glareOpacity = ref(0)

function handleMouseMove(e) {
  if (!cardRef.value) return
  isHovered.value = true
  const rect = cardRef.value.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  const centerX = rect.width / 2
  const centerY = rect.height / 2

  rotX.value = -((y - centerY) / centerY) * 10
  rotY.value = ((x - centerX) / centerX) * 10

  glareX.value = (x / rect.width) * 100
  glareY.value = (y / rect.height) * 100
  glareOpacity.value = 0.35
}

function handleMouseLeave() {
  rotX.value = 0
  rotY.value = 0
  isHovered.value = false
  glareOpacity.value = 0
}

// ── Asynchronous Levitating Animation Style ─────────────────────
const combinedCardStyle = computed(() => {
  const delay = ((props.animIndex % 6) * 0.45).toFixed(2)
  const duration = (3.4 + (props.animIndex % 4) * 0.4).toFixed(2)

  if (isHovered.value && !props.isLocked) {
    return {
      transform: `perspective(1000px) translateY(-15px) rotateX(${rotX.value.toFixed(2)}deg) rotateY(${rotY.value.toFixed(2)}deg) scale(1.03)`
    }
  }

  return {
    animation: `tarot-float ${duration}s ease-in-out ${delay}s infinite`
  }
})

const glareStyle = computed(() => ({
  background: `radial-gradient(circle at ${glareX.value}% ${glareY.value}%, rgba(255,255,255,0.45) 0%, transparent 60%)`,
  opacity: glareOpacity.value
}))

// ── Roman Numerals & Theming ───────────────────────────────────
const romanNumeralsMap = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII']

const romanNumeral = computed(() => {
  if (props.tarotNumeral) return props.tarotNumeral
  const idx = Number(props.orderIndex)
  if (idx >= 1 && idx <= 13) return romanNumeralsMap[idx]
  return String(props.orderIndex)
})

const deckNumeral = computed(() => {
  switch (props.level?.toUpperCase()) {
    case 'A1': return '0'
    case 'A2': return 'I'
    case 'B1': return 'II'
    case 'B2': return 'III'
    case 'C1': return 'IV'
    case 'EX': case 'C2': return 'V'
    default: return '0'
  }
})

const rarityTheme = computed(() => {
  if (props.isBoss) return 'boss'
  if (props.rarity && props.rarity !== 'wood') return props.rarity
  const lvl = props.level?.toUpperCase()
  switch (lvl) {
    case 'A1': return 'wood'
    case 'A2': return 'iron'
    case 'B1': return 'steel'
    case 'B2': return 'gold'
    case 'C1': return 'sapphire'
    case 'EX': case 'C2': return 'ruby'
    default: return 'wood'
  }
})

const rarityIcon = computed(() => {
  switch (rarityTheme.value) {
    case 'wood': return '🪵'
    case 'iron': return '⛓️'
    case 'steel': return '⚔️'
    case 'gold': return '👑'
    case 'sapphire': return '🔮'
    case 'ruby': return '🔥'
    case 'boss': return '💀'
    default: return '⚜'
  }
})

const deckEmoji = computed(() => {
  switch (props.level?.toUpperCase()) {
    case 'A1': return '🌱'
    case 'A2': return '🛡️'
    case 'B1': return '⚡'
    case 'B2': return '👑'
    case 'C1': return '🔮'
    case 'EX': case 'C2': return '🐉'
    default: return '🎴'
  }
})

const lessonGlyph = computed(() => {
  const glyphs = ['🎴', '📜', '🗡️', '🛡️', '⚡', '🗝️', '💎', '🏹', '🔥', '🧭', '🌟']
  const idx = (Number(props.orderIndex) - 1) % glyphs.length
  return glyphs[idx >= 0 ? idx : 0]
})

const tarotBannerTitle = computed(() => {
  if (props.tarotName) return props.tarotName.toUpperCase()
  const num = romanNumeral.value
  return `LESSON ${num}`
})

function handleClick() {
  emit('click')
}
</script>

<style scoped>
/* ═══ ROOT TAROT CARD CONTAINER (1 : 1.75 ASPECT RATIO) ═══ */
.tarot-card-root {
  position: relative;
  cursor: pointer;
  user-select: none;
  transform-style: preserve-3d;
  transition: box-shadow 0.25s ease, filter 0.25s ease;
  will-change: transform, box-shadow;
}

/* Elongated Tarot Dimensions (~1 : 1.75) */
.tarot-card-root.mode-deck {
  width: 200px;
  height: 350px;
}
.tarot-card-root.mode-lesson {
  width: 168px;
  height: 294px;
}
.tarot-card-root.mode-boss {
  width: 205px;
  height: 360px;
  z-index: 10;
}
.tarot-card-root.mode-question {
  width: 100%;
  max-width: 480px;
  min-height: 400px;
}

/* ═══ ASYNCHRONOUS LEVITATION FLOAT ANIMATION ═══ */
@keyframes tarot-float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  50% {
    transform: translateY(-7px) rotate(0.4deg);
  }
}

/* ═══ 3D PHYSICS HOVER LIFT & DEEP DROP-SHADOW ═══ */
.tarot-card-root:hover:not(.is-locked) {
  box-shadow:
    0 22px 35px rgba(0, 0, 0, 0.9),
    0 8px 16px rgba(0, 0, 0, 0.7),
    0 0 15px rgba(245, 158, 11, 0.25) !important;
  z-index: 30;
}

.tarot-card-root.is-locked {
  filter: grayscale(0.75) brightness(0.62);
  cursor: not-allowed;
  animation: none !important;
}

/* Specular Glare Sheen */
.card-glare-overlay {
  position: absolute;
  inset: 0;
  border-radius: 4px;
  pointer-events: none;
  z-index: 35;
  transition: opacity 0.2s ease;
}

/* ═══ RIDER-WAITE DOUBLE ENGRAVING FRAME ═══ */
.tarot-double-frame {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 4px;
  padding: 5px;
  /* Thick black outer line with bevel */
  border: 2.5px solid #1a1008;
  outline: 1.5px solid #2e1d0f;
  outline-offset: -5px;
  background:
    radial-gradient(ellipse at center, #f4e8cc 0%, #ebd7ad 65%, #d8c08e 100%);
  box-shadow:
    0 14px 28px rgba(0, 0, 0, 0.85),
    inset 0 0 14px rgba(92, 60, 26, 0.35);
  display: flex;
}

/* Corner Fleurons / Engraving Rosettes */
.tarot-fleuron {
  position: absolute;
  font-size: 8px;
  color: #1a1008;
  line-height: 1;
  pointer-events: none;
  z-index: 8;
  opacity: 0.85;
}
.f-tl { top: 6px; left: 6px; }
.f-tr { top: 6px; right: 6px; }
.f-bl { bottom: 6px; left: 6px; }
.f-br { bottom: 6px; right: 6px; }

/* ═══ PARCHMENT SHEET WITH WOODCUT VIGNETTE ═══ */
.tarot-parchment-sheet {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 2px;
  background:
    radial-gradient(ellipse at center, #f5ebd0 0%, #ecdab2 60%, #ccae76 100%);
  border: 1.5px solid #1a1008;
  box-shadow: inset 0 0 14px rgba(92, 60, 26, 0.45);
  padding: 7px 9px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  overflow: hidden;
}

.parchment-texture-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background-image:
    repeating-linear-gradient(0deg, transparent, transparent 15px, rgba(92, 60, 26, 0.06) 16px),
    repeating-linear-gradient(90deg, transparent, transparent 30px, rgba(92, 60, 26, 0.04) 31px);
  mix-blend-mode: multiply;
  opacity: 0.85;
}

/* ═══ HEADER ROW (ROMAN NUMERAL & SIGIL) ═══ */
.tarot-header-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 5;
  padding-bottom: 2px;
}

.tarot-arcana-num {
  font-family: 'Cinzel', 'Georgia', serif;
  font-size: 15px;
  font-weight: 900;
  color: #1a1008;
  letter-spacing: 1px;
  text-shadow: 1px 1px 0 rgba(255, 255, 255, 0.5);
}

.tarot-crown-sigil {
  font-size: 13px;
  color: #78350f;
  filter: drop-shadow(0 1px 1px rgba(0,0,0,0.3));
}

.tarot-mastered-seal {
  font-size: 11px;
  font-weight: 900;
  background: #15803d;
  color: #fef08a;
  padding: 0 5px;
  border-radius: 999px;
  border: 1px solid #166534;
}

.tarot-locked-seal {
  font-size: 11px;
  color: #78350f;
}

/* ═══ WOODCUT ENGRAVING ART FRAME ═══ */
.tarot-woodcut-box {
  height: 130px;
  margin: 4px 0;
  border: 1.5px solid #1a1008;
  border-radius: 2px;
  background:
    radial-gradient(circle, rgba(255, 255, 255, 0.5) 0%, rgba(220, 195, 150, 0.7) 85%),
    repeating-linear-gradient(45deg, transparent 0px, transparent 3px, rgba(26, 16, 8, 0.06) 4px);
  box-shadow: inset 0 0 10px rgba(92, 60, 26, 0.5);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
  z-index: 5;
}

.tarot-woodcut-box.lesson-woodcut {
  height: 98px;
}

.woodcut-line-hatch {
  position: absolute;
  inset: 0;
  background-image: repeating-linear-gradient(135deg, transparent, transparent 4px, rgba(26, 16, 8, 0.04) 5px);
  pointer-events: none;
}

.woodcut-inner-circle {
  width: 76px;
  height: 76px;
  border-radius: 50%;
  border: 1.5px dashed #1a1008;
  display: flex;
  align-items: center;
  justify-content: center;
}

.woodcut-deck-emoji {
  font-size: 36px;
  filter: sepia(0.3) contrast(1.2) drop-shadow(0 2px 4px rgba(0,0,0,0.4));
}

.tarot-antique-glyph {
  font-size: 34px;
  filter: sepia(0.4) contrast(1.25) grayscale(0.15) drop-shadow(0 2px 4px rgba(0,0,0,0.35));
}

.tarot-level-tab {
  position: absolute;
  bottom: 4px;
  background: #1a1008;
  color: #fef3c7;
  font-family: 'Cinzel', serif;
  font-size: 9px;
  font-weight: 900;
  padding: 1px 7px;
  border-radius: 2px;
  letter-spacing: 1px;
}

.wax-stamp-completed {
  position: absolute;
  bottom: 5px;
  background: #15803d;
  color: #fff;
  font-family: 'Cinzel', serif;
  font-size: 8.5px;
  font-weight: 900;
  padding: 1px 6px;
  border-radius: 2px;
  letter-spacing: 0.8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.5);
}

/* ═══ META & TITLES ═══ */
.tarot-deck-meta, .tarot-lesson-meta {
  text-align: center;
  z-index: 5;
}

.tarot-deck-title {
  font-family: 'Cinzel', 'Georgia', serif;
  font-size: 13.5px;
  font-weight: 900;
  color: #1a1008;
  line-height: 1.25;
}

.tarot-deck-lore {
  font-size: 9.5px;
  color: #4a2c11;
  line-height: 1.25;
  margin-top: 2px;
}

.tarot-lesson-name {
  font-family: 'Cinzel', 'Georgia', serif;
  font-size: 11px;
  font-weight: 900;
  color: #1a1008;
  line-height: 1.2;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tarot-lesson-stats {
  font-size: 9px;
  color: #5c3c1d;
  margin-top: 1px;
  font-weight: 600;
}

/* ═══ BOTTOM NAMEPLATE BANNER ("THE FOOL" STYLE) ═══ */
.tarot-nameplate-banner {
  background: #e8d7b3;
  border: 1.5px solid #1a1008;
  border-radius: 2px;
  padding: 3px 6px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.7);
  z-index: 5;
}

.tarot-nameplate-banner.lesson-nameplate {
  justify-content: center;
  padding: 3px 6px;
}

.tarot-nameplate-text {
  font-family: 'Cinzel', 'Georgia', serif;
  font-size: 9.5px;
  font-weight: 900;
  color: #1a1008;
  letter-spacing: 1.2px;
  text-transform: uppercase;
}

.tarot-cards-count {
  font-size: 8.5px;
  font-weight: 800;
  color: #78350f;
  display: flex;
  align-items: center;
  gap: 3px;
}

/* ═══ BOSS CARD: CORRUPTED BLOOD TAROT ═══ */
.frame-boss .tarot-double-frame {
  border-color: #3f0707;
  outline-color: #7f1d1d;
  background: radial-gradient(ellipse at center, #7f1d1d 0%, #450a0a 65%, #180303 100%);
  animation: boss-pulse-aura 2.8s infinite alternate ease-in-out;
}

.frame-boss .tarot-parchment-sheet {
  background: radial-gradient(ellipse at center, #5b1010 0%, #300606 60%, #120202 100%);
  border-color: #991b1b;
  box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.95);
}

.frame-boss .tarot-fleuron { color: #fca5a5; }
.boss-header .tarot-arcana-num { color: #fecaca; }
.boss-skull-badge { font-size: 15px; }

.boss-woodcut {
  height: 115px;
  background: radial-gradient(circle, #450a0a, #000);
  border-color: #dc2626;
}

.boss-vortex-glow {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at center, rgba(220, 38, 38, 0.3) 0%, transparent 70%);
  animation: boss-eye-vortex 2s infinite alternate ease-in-out;
}

@keyframes boss-eye-vortex {
  from { transform: scale(0.9); opacity: 0.7; }
  to { transform: scale(1.15); opacity: 1; }
}

.boss-creature-symbol {
  font-size: 42px;
  filter: drop-shadow(0 0 10px #ef4444);
}

.boss-hardcore-tag {
  position: absolute;
  bottom: 4px;
  background: #dc2626;
  color: #fff;
  font-family: 'Cinzel', serif;
  font-size: 8px;
  font-weight: 900;
  padding: 1px 6px;
  border-radius: 2px;
  letter-spacing: 0.5px;
}

.boss-name-text {
  font-family: 'Cinzel', 'Georgia', serif;
  font-size: 13.5px;
  font-weight: 900;
  color: #fecaca;
  text-shadow: 0 0 8px rgba(220, 38, 38, 0.8);
}

.boss-meta-desc {
  font-size: 9px;
  color: #f87171;
}

.boss-nameplate {
  background: #1f0505;
  border-color: #b91c1c;
  justify-content: center;
}
.boss-title { color: #fca5a5; }

.boss-chains-overlay {
  position: absolute;
  inset: -6px;
  pointer-events: none;
  z-index: 25;
}
.boss-chain {
  position: absolute;
  font-size: 18px;
  filter: drop-shadow(0 2px 6px #000);
}
.chain-top-left { top: -4px; left: -2px; transform: rotate(-25deg); }
.chain-top-right { top: -4px; right: -2px; transform: rotate(25deg); }
.boss-skull-crest {
  position: absolute;
  bottom: -10px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 20px;
  filter: drop-shadow(0 0 10px #dc2626);
}

/* Pulsating Boss Aura */
@keyframes boss-pulse-aura {
  0% {
    box-shadow:
      0 18px 36px rgba(0, 0, 0, 0.95),
      0 0 18px rgba(185, 28, 28, 0.65);
  }
  100% {
    box-shadow:
      0 24px 48px rgba(0, 0, 0, 1),
      0 0 32px rgba(239, 68, 68, 0.95),
      0 0 45px rgba(153, 27, 27, 0.45);
  }
}

/* Boss Hover Tremble */
.tarot-card-root.is-boss:hover {
  animation: boss-hover-tremble 0.18s infinite ease-in-out !important;
}

@keyframes boss-hover-tremble {
  0% { transform: perspective(1000px) translateY(-15px) rotateX(10deg) scale(1.04) translate(0, 0); }
  25% { transform: perspective(1000px) translateY(-15px) rotateX(10deg) scale(1.04) translate(-1.5px, 1px); }
  50% { transform: perspective(1000px) translateY(-15px) rotateX(10deg) scale(1.04) translate(1px, -1.5px); }
  75% { transform: perspective(1000px) translateY(-15px) rotateX(10deg) scale(1.04) translate(-1px, -1px); }
  100% { transform: perspective(1000px) translateY(-15px) rotateX(10deg) scale(1.04) translate(1.5px, 1px); }
}
</style>
