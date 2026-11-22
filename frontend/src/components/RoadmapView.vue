<template>
  <div class="hearthstone-table-scene">
    <!-- Deep Vignette Overlay across the entire screen for dark fantasy tavern focus -->
    <div class="screen-vignette-overlay"></div>

    <!-- ══════════════════════════════════════════════════════════
         TIER 1 (UPPER ~38%): MEDIEVAL TAVERN INTERIOR & GOBLIN BARKEEP
         ══════════════════════════════════════════════════════════ -->
    <div class="tavern-upper-tier">
      <!-- Dark ambient shadow blend into rafters -->
      <div class="tavern-rafters-shadow"></div>

      <!-- Warm hanging chandelier spotlight glow -->
      <div class="tavern-ambient-hearth"></div>

      <!-- Goblin Tavern Keeper Grimtok positioned right at the seam -->
      <div class="tavern-barkeep-container">
        <TavernKeeper />
      </div>
    </div>

    <!-- ══════════════════════════════════════════════════════════
         INTERACTIVE TABLE PROPS (BOOK & HEART STATUE HOTSPOTS)
         ══════════════════════════════════════════════════════════ -->
    <!-- Interactive Grimoire Book on Left Table -->
    <div
      class="tavern-grimoire-book"
      @click="$emit('open-dictionary')"
      title="Гримуар заклинаний (Словарь): Нажмите, чтобы открыть"
      role="button"
      tabindex="0"
      @keydown.enter="$emit('open-dictionary')"
    >
      <img
        src="/book_closed.png"
        alt="Гримуар"
        class="grimoire-book-img book-closed"
      />
      <img
        src="/book_open.png"
        alt="Открытый Гримуар"
        class="grimoire-book-img book-open"
      />
    </div>

    <!-- Interactive Heart Statue on Right Table (Tic-Tac-Toe Mini-game) -->
    <div
      class="tavern-statue-hotspot"
      @click="$emit('open-tictactoe')"
      title="Статуэтка Сердца: Испытание «Крестики-нолики» (Восстановление жизней)"
      role="button"
      tabindex="0"
      @keydown.enter="$emit('open-tictactoe')"
    >
      <img
        src="/heart_statue.png"
        alt="Статуэтка Сердца"
        class="heart-statue-img"
        @error="statueError = true"
      />
      <!-- Glowing ruby crystal fallback if image file is pending upload -->
      <div v-if="statueError" class="statue-ruby-fallback">
        <span class="ruby-gem">💎</span>
        <span class="ruby-heart">❤️</span>
      </div>
      <div class="hotspot-rune-tag statue-tag">
        <span class="rune-icon">⚔️</span>
        <span class="rune-label">ИСПЫТАНИЕ</span>
        <span class="rune-sub">+1 ❤️</span>
      </div>
    </div>

    <!-- ══════════════════════════════════════════════════════════
         TIER 2 (LOWER ~62%): 3D WEATHERED WOOD TABLETOP SURFACE
         ══════════════════════════════════════════════════════════ -->
    <div class="tavern-table-tier" :class="{ 'table-tremble': isBossHovered }">
      <!-- Table Depth Bevel & Seam Shadow -->
      <div class="table-seam-depth-shadow"></div>

      <!-- Spotlight cone shining directly from tavern lamps onto the cards -->
      <div class="table-center-spotlight"></div>

      <!-- ══════════════════════════════════════════════════════════
           VIEW 1: THE 6 MAJOR DECKS (ГЛАВНЫЙ СТОЛ С 6 КОЛОДАМИ ТАРО)
           ══════════════════════════════════════════════════════════ -->
      <div v-if="!unpackedDeck" class="decks-selection-stage">
        <!-- Stage Title Plaque: Antique Carved Wood & Brass Rivets -->
        <div class="tavern-plaque-title">
          <div class="plaque-rivet p-left"></div>
          <span class="plaque-sigil">⚜</span>
          <h2 class="plaque-heading">ВЫБЕРИТЕ КОЛОДУ ТАРО ДЛЯ ИСПЫТАНИЯ</h2>
          <span class="plaque-sigil">⚜</span>
          <div class="plaque-rivet p-right"></div>
        </div>

        <!-- 6 Massive Tarot Decks Grid with 3D Depth & Staggered Levitation -->
        <div class="major-decks-grid">
          <GameCard
            v-for="(deck, dIdx) in majorDecks"
            :key="deck.id"
            mode="deck"
            :level="deck.id"
            :rarity="deck.rarity"
            :title="deck.name"
            :description="deck.desc"
            :completed-count="getDeckCompletedCount(deck.id)"
            :total-count="10"
            :is-locked="false"
            :anim-index="dIdx"
            @click="unpackDeck(deck)"
          />
        </div>
      </div>

      <!-- ══════════════════════════════════════════════════════════
           VIEW 2: UNPACKED DECK (РАСКЛАДКА 10 КАРТ + 11-Я КАРТА БОССА)
           ══════════════════════════════════════════════════════════ -->
      <div v-else class="unpacked-deck-stage">
        <!-- Deck Header & Navigation Bar -->
        <div class="unpacked-deck-nav">
          <button class="btn-pack-deck" @click="packDeckBack" title="Собрать карты обратно в колоду">
            <span class="arrow-back">⮌</span>
            <span class="pack-label">Собрать колоду (Назад к столу)</span>
          </button>

          <div class="deck-active-banner">
            <span class="deck-gem-indicator">{{ unpackedDeck.emoji }}</span>
            <div>
              <h3 class="active-deck-title">Колода {{ unpackedDeck.id }}: {{ unpackedDeck.name }}</h3>
              <p class="active-deck-sub">10 карт Таро + Финальный Босс Ранга</p>
            </div>
          </div>

          <div class="deck-quick-scroll-btns">
            <button class="table-scroll-btn" @click="scrollTrack(-1)" title="Сдвинуть карты влево">◀</button>
            <button class="table-scroll-btn" @click="scrollTrack(1)" title="Сдвинуть карты вправо">▶</button>
          </div>
        </div>

        <!-- 3D Table Cards Track with Deal Transitions and Floating Delays -->
        <div class="table-cards-track-viewport" ref="trackRef" @wheel.prevent="onWheelScroll">
          <TransitionGroup name="deal-card" tag="div" class="table-cards-line">
            <!-- 10 Lesson Cards in sequence from CEFR dataset -->
            <div
              v-for="(card, idx) in currentDeckLessons"
              :key="card.id || idx"
              class="dealt-card-slot"
              :style="{ transitionDelay: `${idx * 40}ms` }"
            >
              <GameCard
                mode="lesson"
                :level="unpackedDeck.id"
                :rarity="unpackedDeck.rarity"
                :title="card.title"
                :order-index="card.order_index"
                :tarot-name="card.tarot_card_name || ('LESSON ' + card.order_index)"
                :tarot-numeral="card.tarot_numeral || String(card.order_index)"
                :questions-count="card.questions?.length || card.questions_count || 6"
                :xp-reward="card.earned_xp || 80"
                :is-completed="isLessonCompleted(card)"
                :is-locked="isLessonLocked(card, idx)"
                :anim-index="idx"
                @click="handleCardClick(card, idx)"
              />
            </div>

            <!-- 11th CARD: THE EPIC HARDCORE BOSS CARD (CORRUPTED TAROT) -->
            <div
              :key="'boss-' + unpackedDeck.id"
              class="dealt-card-slot boss-slot"
              :style="{ transitionDelay: `${(currentDeckLessons.length + 1) * 40}ms` }"
              @mouseenter="isBossHovered = true"
              @mouseleave="isBossHovered = false"
            >
              <GameCard
                mode="boss"
                :is-boss="true"
                :level="unpackedDeck.id"
                :rarity="'boss'"
                :title="bossCardInfo.name"
                :boss-emoji="bossCardInfo.emoji"
                :is-locked="isBossLocked"
                :anim-index="11"
                @click="handleBossClick"
              />
            </div>
          </TransitionGroup>
        </div>
      </div>

      <!-- ══════════════════════════════════════════════════════════
           BOTTOM: GOBLIN TIP SCROLL PLAQUE WITH WAX SEAL
           ══════════════════════════════════════════════════════════ -->
      <div class="goblin-tips-bar">
        <div class="tips-scroll-plaque" @click="cycleTip" title="Нажмите для следующего совета">
          <div class="scroll-wax-seal">📜</div>
          <div class="tips-text-content">
            <span class="tips-barkeep-label">Совет Трактирщика Гримтока:</span>
            <span class="tips-quote-text">«{{ currentTip }}»</span>
          </div>
          <button class="tips-next-btn" title="Следующий совет">
            Дальше ➔
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import TavernKeeper from './TavernKeeper.vue'
import GameCard from './GameCard.vue'
import { lessonsData, goblinQuotes } from '../data/lessonsData.js'

const props = defineProps({
  roadmap: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  completedCount: { type: Number, default: 0 },
  totalCount: { type: Number, default: 0 },
  dictCount: { type: Number, default: 0 }
})

const emit = defineEmits(['node-click', 'change-level', 'start-lesson', 'open-tictactoe', 'open-dictionary'])
const statueError = ref(false)

// ── 6 Major Collectible Decks ─────────────────────────────────
const majorDecks = [
  {
    id: 'A1',
    name: 'Врата Странника',
    desc: 'Основы английского: глагол to be, артикли, знакомство и заказ в таверне.',
    rarity: 'wood',
    emoji: '🌱'
  },
  {
    id: 'A2',
    name: 'Оружейная Стражей',
    desc: 'Прошедшее время, Past Simple, сравнения, модальные глаголы и Present Perfect.',
    rarity: 'iron',
    emoji: '🛡️'
  },
  {
    id: 'B1',
    name: 'Башня Чародея',
    desc: 'Средний ранг: сложные времена, Past Continuous, пассивный залог и герундий.',
    rarity: 'steel',
    emoji: '⚔️'
  },
  {
    id: 'B2',
    name: 'Тронный Зал',
    desc: 'Выше среднего: условные наклонения (Conditionals), косвенная речь, фразовые глаголы.',
    rarity: 'gold',
    emoji: '👑'
  },
  {
    id: 'C1',
    name: 'Цитадель Архимага',
    desc: 'Продвинутый уровень: идиомы, инверсия, беглость речи и тонкости контекста.',
    rarity: 'sapphire',
    emoji: '🔮'
  },
  {
    id: 'EX',
    name: 'Инфернальный Разлом',
    desc: 'Логово древнего дракона: скоростной блиц и битва на выживание.',
    rarity: 'ruby',
    emoji: '🐉'
  }
]

// ── Unpack / Deal State ───────────────────────────────────────
const unpackedDeck = ref(null)
const trackRef = ref(null)
const isBossHovered = ref(false)

function unpackDeck(deck) {
  unpackedDeck.value = deck
  emit('change-level', deck.id)
  setTimeout(() => {
    if (trackRef.value) {
      trackRef.value.scrollTo({ left: 0, behavior: 'smooth' })
    }
  }, 100)
}

function packDeckBack() {
  unpackedDeck.value = null
  emit('change-level', 'ALL')
}

// ── Lessons for current unpacked deck from CEFR dataset ───────
const currentDeckLessons = computed(() => {
  if (!unpackedDeck.value) return []
  const lvl = unpackedDeck.value.id

  // 1. First preference: curated CEFR data from lessonsData.js
  const cefrLessons = lessonsData.filter(l => l.level === lvl)
  if (cefrLessons.length > 0) {
    return cefrLessons
  }

  // 2. Second preference: server roadmap lessons for this level
  const serverLessons = props.roadmap.filter(item => {
    const isLevelMatch = item.level?.toUpperCase() === lvl
    const isNotBoss = item.node_type !== 'boss_node'
    return isLevelMatch && isNotBoss
  })

  if (serverLessons.length > 0) return serverLessons

  // 3. Fallback: 10 structured lessons
  return Array.from({ length: 10 }, (_, i) => ({
    id: `syn-${lvl}-${i + 1}`,
    level: lvl,
    order_index: i + 1,
    title: `${lvl}. Урок ${i + 1}: Арканы Знаний`,
    tarot_card_name: `ARCANA ${i + 1}`,
    tarot_numeral: String(i + 1),
    questions_count: 6,
    earned_xp: 80,
    status: i === 0 ? 'unlocked' : 'locked',
    node_type: 'lesson',
    questions: []
  }))
})

// ── Boss Card Data ────────────────────────────────────────────
const bossCardInfo = computed(() => {
  const lvl = unpackedDeck.value?.id || 'A1'
  if (lvl === 'A1') {
    return { id: 11, name: 'Grammar Goblin', title: 'Гоблин Грамматики', emoji: '👹', level: 'A1' }
  }
  if (lvl === 'A2') {
    return { id: 21, name: 'Tense Titan', title: 'Титан Временных Форм', emoji: '🗿', level: 'A2' }
  }
  if (lvl === 'B1') {
    return { id: 31, name: 'Shadow Overlord', title: 'Теневой Владыка', emoji: '👻', level: 'B1' }
  }
  if (lvl === 'B2') {
    return { id: 41, name: 'Chrono Dragon', title: 'Хроно-Дракон', emoji: '🐉', level: 'B2' }
  }
  return { id: 51, name: 'Archdemon Lexicon', title: 'Архидемон Лексикона', emoji: '👑', level: 'C1' }
})

const isBossLocked = computed(() => {
  const completed = currentDeckLessons.value.filter(l => isLessonCompleted(l)).length
  return completed < 3
})

function isLessonCompleted(card) {
  const found = props.roadmap.find(r => r.id === card.id || (r.order_index === card.order_index && r.level === card.level))
  return found?.status === 'completed'
}

function isLessonLocked(card, idx) {
  if (idx === 0) return false
  const prev = currentDeckLessons.value[idx - 1]
  if (isLessonCompleted(prev)) return false
  const found = props.roadmap.find(r => r.id === card.id)
  return found?.status === 'locked' && !isLessonCompleted(prev)
}

function handleCardClick(card, idx) {
  if (isLessonLocked(card, idx)) {
    alert('Карта заперта! Пройдите предыдущее испытание, путник.')
    return
  }
  emit('node-click', card)
}

function handleBossClick() {
  const info = bossCardInfo.value
  emit('node-click', {
    id: info.id,
    level: info.level,
    title: info.name,
    node_type: 'boss_node',
    status: isBossLocked.value ? 'locked' : 'unlocked'
  })
}

function getDeckCompletedCount(levelId) {
  return props.roadmap.filter(item => item.level?.toUpperCase() === levelId && item.status === 'completed').length
}

function scrollTrack(dir) {
  if (trackRef.value) {
    trackRef.value.scrollBy({ left: dir * 360, behavior: 'smooth' })
  }
}

function onWheelScroll(e) {
  if (trackRef.value) {
    trackRef.value.scrollBy({ left: e.deltaY * 1.5, behavior: 'auto' })
  }
}

// ── Goblin Tips Rotation ──────────────────────────────────────
const tipIndex = ref(0)
const currentTip = computed(() => goblinQuotes[tipIndex.value % goblinQuotes.length])
let tipTimer = null

function cycleTip() {
  tipIndex.value = (tipIndex.value + 1) % goblinQuotes.length
}

onMounted(() => {
  tipTimer = setInterval(cycleTip, 9000)
})

onUnmounted(() => {
  clearInterval(tipTimer)
})
</script>

<style scoped>
.hearthstone-table-scene {
  width: 100vw;
  height: 100vh;
  position: relative;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  user-select: none;
  background-image:
    radial-gradient(ellipse at 50% 35%, rgba(245, 158, 11, 0.04) 0%, rgba(20, 10, 5, 0.25) 50%, rgba(5, 2, 1, 0.75) 85%, #020101 100%),
    url('/tavern_bg.jpg');
  background-size: cover;
  background-position: center bottom;
  background-repeat: no-repeat;
}

/* ═══ SCREEN-WIDE DEEP VIGNETTE OVERLAY ═══ */
.screen-vignette-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: radial-gradient(ellipse at 50% 55%, transparent 32%, rgba(12, 6, 2, 0.55) 65%, rgba(0, 0, 0, 0.95) 100%);
  z-index: 35;
}

/* ══════════════════════════════════════════════════════════
   TIER 1 (UPPER ~38%): TAVERN INTERIOR & KEEPER
   ══════════════════════════════════════════════════════════ */
.tavern-upper-tier {
  height: 38vh;
  min-height: 230px;
  max-height: 310px;
  width: 100%;
  position: relative;
  flex-shrink: 0;
  background: transparent;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  z-index: 10;
}

.tavern-rafters-shadow {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: linear-gradient(180deg, rgba(0, 0, 0, 0.9) 0%, rgba(15, 8, 3, 0.3) 45%, rgba(10, 5, 2, 0.75) 100%);
  z-index: 1;
}

.tavern-ambient-hearth {
  position: absolute;
  top: 10%;
  left: 50%;
  transform: translateX(-50%);
  width: 700px;
  height: 250px;
  background: radial-gradient(ellipse at 50% 30%, rgba(245, 158, 11, 0.22) 0%, rgba(180, 83, 9, 0.08) 50%, transparent 80%);
  pointer-events: none;
  z-index: 2;
}

.tavern-barkeep-container {
  width: 100%;
  height: 100%;
  position: relative;
  z-index: 5;
  display: flex;
  justify-content: center;
  align-items: flex-end;
}

/* ══════════════════════════════════════════════════════════
   INTERACTIVE TABLE PROPS (BOOK & HEART STATUE HOTSPOTS)
   ══════════════════════════════════════════════════════════ */
/* Interactive Grimoire Book on Left Table */
.tavern-grimoire-book {
  position: absolute;
  top: 54%;
  left: 2%;
  width: clamp(160px, 14vw, 205px);
  height: clamp(140px, 19vh, 185px);
  z-index: 28;
  cursor: pointer;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  outline: none;
  transition: transform 0.35s ease, filter 0.35s ease;
}

.tavern-grimoire-book:hover {
  transform: scale(1.06) translateY(-4px);
  filter: drop-shadow(0 0 18px rgba(255, 190, 70, 0.85));
}

.grimoire-book-img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
  transition: opacity 0.35s ease, transform 0.35s ease;
  user-select: none;
  pointer-events: none;
}

.grimoire-book-img.book-closed {
  opacity: 1;
}

.grimoire-book-img.book-open {
  opacity: 0;
}

.tavern-grimoire-book:hover .book-closed {
  opacity: 0;
}

.tavern-grimoire-book:hover .book-open {
  opacity: 1;
}

/* Heart statue on right table */
.tavern-statue-hotspot {
  position: absolute;
  top: 55%;
  right: 3.5%;
  width: clamp(100px, 13vw, 190px);
  height: clamp(110px, 26vh, 220px);
  z-index: 28;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
  outline: none;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}
.heart-statue-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  filter: drop-shadow(0 8px 18px rgba(0, 0, 0, 0.85));
  transition: all 0.35s ease;
}
.tavern-statue-hotspot:hover .heart-statue-img {
  transform: scale(1.08) translateY(-6px);
  filter: drop-shadow(0 0 25px rgba(239, 68, 68, 0.95)) drop-shadow(0 0 50px rgba(220, 38, 38, 0.6));
}

/* Fallback ruby crystal */
.statue-ruby-fallback {
  width: 80px;
  height: 90px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
  transition: all 0.35s ease;
}
.ruby-gem {
  font-size: 42px;
  filter: drop-shadow(0 0 10px rgba(239, 68, 68, 0.8));
}
.ruby-heart {
  font-size: 24px;
  margin-top: -16px;
  filter: drop-shadow(0 0 8px #f43f5e);
}
.tavern-statue-hotspot:hover .statue-ruby-fallback {
  transform: scale(1.12) translateY(-6px);
  filter: drop-shadow(0 0 25px rgba(239, 68, 68, 0.95));
}

/* Hotspot tags / plaques */
.hotspot-rune-tag {
  position: absolute;
  bottom: -4px;
  background: linear-gradient(180deg, #2b1509 0%, #150903 100%);
  border: 1.5px solid #78350f;
  outline: 1px solid rgba(245, 158, 11, 0.3);
  border-radius: 999px;
  padding: 3px 12px;
  display: flex;
  align-items: center;
  gap: 6px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.8);
  white-space: nowrap;
  pointer-events: none;
  transition: all 0.25s ease;
}
.tavern-book-hotspot:hover .book-tag {
  border-color: #f59e0b;
  outline-color: #fde68a;
  box-shadow: 0 0 15px rgba(245, 158, 11, 0.5);
  transform: translateY(-2px);
}
.tavern-statue-hotspot:hover .statue-tag {
  border-color: #ef4444;
  outline-color: #fca5a5;
  box-shadow: 0 0 15px rgba(239, 68, 68, 0.5);
  transform: translateY(-2px);
}
.rune-icon { font-size: 14px; }
.rune-label {
  font-family: 'Cinzel', serif;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.08em;
  color: #fef3c7;
}
.rune-pill {
  background: #78350f;
  color: #fde68a;
  font-size: 10px;
  font-weight: 800;
  padding: 1px 6px;
  border-radius: 999px;
}
.rune-sub {
  color: #f87171;
  font-size: 10.5px;
  font-weight: 800;
}

/* ══════════════════════════════════════════════════════════
   TIER 2 (LOWER ~62%): 3D WOOD TABLETOP SURFACE
   ══════════════════════════════════════════════════════════ */
.tavern-table-tier {
  flex: 1;
  position: relative;
  background: transparent;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: 6px clamp(120px, 16vw, 240px) 10px;
  z-index: 20;
}

/* Seam Depth Shadow between Tavern & Table */
.table-seam-depth-shadow {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 25px;
  background: linear-gradient(180deg, rgba(0, 0, 0, 0.6) 0%, transparent 100%);
  pointer-events: none;
  z-index: 2;
}

.table-center-spotlight {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 950px;
  height: 420px;
  background: radial-gradient(ellipse at 50% 0%, rgba(245, 158, 11, 0.20) 0%, rgba(180, 83, 9, 0.06) 50%, transparent 80%);
  pointer-events: none;
  z-index: 2;
}

/* ═══ VIEW 1: 6 MAJOR DECKS STAGE ═══ */
.decks-selection-stage {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
  z-index: 5;
  gap: 12px;
}

/* Plaque title */
.tavern-plaque-title {
  position: relative;
  background:
    linear-gradient(180deg, #381d08 0%, #1e0e04 60%, #100702 100%),
    repeating-linear-gradient(90deg, transparent 0px, transparent 20px, rgba(0,0,0,0.2) 21px);
  border: 2px solid #78350f;
  border-bottom: 3px solid #140702;
  border-radius: 999px;
  padding: 5px 34px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow:
    0 10px 25px rgba(0, 0, 0, 0.9),
    inset 0 2px 2px rgba(254, 240, 138, 0.3),
    inset 0 -2px 4px rgba(0, 0, 0, 0.8);
}

.plaque-rivet {
  position: absolute;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #fef08a 0%, #b45309 60%, #451a03 100%);
  box-shadow: 0 1px 2px #000;
}
.plaque-rivet.p-left { left: 12px; }
.plaque-rivet.p-right { right: 12px; }

.plaque-sigil {
  font-size: 15px;
  color: #f59e0b;
  filter: drop-shadow(0 0 6px rgba(245, 158, 11, 0.6));
}

.plaque-heading {
  font-family: 'Cinzel', 'Georgia', serif;
  font-size: 13px;
  font-weight: 900;
  letter-spacing: 2px;
  background: linear-gradient(90deg, #f59e0b, #fef08a 50%, #f59e0b);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 2px 4px rgba(0,0,0,0.8);
}

/* 6 Decks Grid with 3D Depth */
.major-decks-grid {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  flex-wrap: wrap;
  max-width: 1480px;
  padding: 4px 0;
  perspective: 1200px;
}

/* ═══ VIEW 2: UNPACKED DECK (10 LESSONS + BOSS) ═══ */
.unpacked-deck-stage {
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 5;
  gap: 8px;
}

.unpacked-deck-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 2px 8px;
}

.btn-pack-deck {
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(180deg, #3b1f09 0%, #1f0f04 100%);
  border: 1.5px solid #78350f;
  border-radius: 12px;
  padding: 6px 16px;
  color: #fef3c7;
  font-size: 12px;
  font-weight: 900;
  cursor: pointer;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.75), inset 0 1px 1px rgba(254, 240, 138, 0.3);
  transition: all 0.2s;
}
.btn-pack-deck:hover {
  transform: translateY(-2px);
  border-color: #f59e0b;
  box-shadow: 0 6px 18px rgba(245, 158, 11, 0.35);
}
.arrow-back { font-size: 15px; color: #f59e0b; }

.deck-active-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(12, 7, 3, 0.92);
  border: 1.5px solid #78350f;
  border-radius: 999px;
  padding: 4px 22px;
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.85);
}
.deck-gem-indicator { font-size: 22px; }
.active-deck-title { font-family: 'Cinzel', serif; font-size: 13.5px; font-weight: 900; color: #fef3c7; }
.active-deck-sub { font-size: 10px; color: #a8a29e; }

.deck-quick-scroll-btns {
  display: flex;
  gap: 8px;
}
.table-scroll-btn {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: #1c1006;
  border: 1.5px solid #78350f;
  color: #fbbf24;
  font-size: 13px;
  cursor: pointer;
  box-shadow: 0 4px 10px rgba(0,0,0,0.8);
  transition: all 0.2s;
}
.table-scroll-btn:hover {
  border-color: #f59e0b;
  transform: translateY(-1px);
}

/* Cards track viewport */
.table-cards-track-viewport {
  flex: 1;
  display: flex;
  align-items: center;
  overflow-x: auto;
  overflow-y: hidden;
  padding: 10px 24px 18px;
  scrollbar-width: thin;
  scrollbar-color: #78350f transparent;
  perspective: 1200px;
}

.table-cards-line {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 6px 0;
}

.dealt-card-slot {
  flex-shrink: 0;
  perspective: 1000px;
}

.dealt-card-slot.boss-slot {
  margin-left: 14px;
}

/* ═══ GOBLIN TIPS BAR AT BOTTOM (PARCHMENT SCROLL) ═══ */
.goblin-tips-bar {
  display: flex;
  justify-content: center;
  position: relative;
  z-index: 10;
  padding-top: 2px;
}

.tips-scroll-plaque {
  display: flex;
  align-items: center;
  gap: 14px;
  max-width: 860px;
  width: 100%;
  background:
    radial-gradient(ellipse at center, #eedbb5 0%, #d4bc8b 70%, #b89862 100%),
    repeating-linear-gradient(45deg, transparent 0px, transparent 15px, rgba(92, 60, 26, 0.06) 16px);
  border: 2px solid #5a3c1a;
  border-radius: 10px;
  padding: 5px 18px;
  box-shadow:
    0 8px 24px rgba(0, 0, 0, 0.85),
    inset 0 1px 2px rgba(255, 255, 255, 0.7),
    inset 0 0 12px rgba(92, 60, 26, 0.4);
  cursor: pointer;
  transition: all 0.2s;
}
.tips-scroll-plaque:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.95);
}

.scroll-wax-seal {
  font-size: 20px;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.5));
}

.tips-text-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1px;
  min-width: 0;
}

.tips-barkeep-label {
  font-family: 'Cinzel', serif;
  font-size: 10px;
  font-weight: 900;
  color: #78350f;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

.tips-quote-text {
  font-size: 12px;
  font-weight: 700;
  color: #2e1503;
  line-height: 1.3;
  font-style: italic;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tips-next-btn {
  background: #78350f;
  border: 1px solid #451a03;
  color: #fef3c7;
  font-size: 10.5px;
  font-weight: 900;
  padding: 4px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.15s;
  white-space: nowrap;
}
.tips-next-btn:hover { background: #b45309; }

/* ═══ DEAL ANIMATION ═══ */
.deal-card-enter-active {
  transition: all 0.55s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.deal-card-leave-active {
  transition: all 0.3s ease;
}
.deal-card-enter-from {
  opacity: 0;
  transform: translateY(-120px) rotate(-15deg) scale(0.6);
}
.deal-card-leave-to {
  opacity: 0;
  transform: translateY(60px) scale(0.7);
}

/* ═══ TABLE TREMBLE (ON BOSS HOVER) ═══ */
.table-tremble {
  animation: tavern-screen-rumble 0.22s infinite ease-in-out;
}

@keyframes tavern-screen-rumble {
  0% { transform: translate(0, 0); }
  25% { transform: translate(-1.5px, 1px) rotate(-0.1deg); }
  50% { transform: translate(1px, -1.5px) rotate(0.1deg); }
  75% { transform: translate(-1px, -1px) rotate(0deg); }
  100% { transform: translate(1.5px, 1px) rotate(-0.05deg); }
}

/* ═══ RESPONSIVE MOBILE ADAPTATION ═══ */
@media (max-width: 900px) {
  .tavern-table-tier {
    padding: 6px 14px 10px;
  }
  .tavern-grimoire-book {
    top: auto;
    bottom: 55px;
    left: 8px;
    width: 80px;
    height: 72px;
  }
  .tavern-statue-hotspot {
    top: auto;
    bottom: 55px;
    right: 8px;
    width: 72px;
    height: 72px;
  }
  .hotspot-rune-tag {
    display: none;
  }
}
</style>
