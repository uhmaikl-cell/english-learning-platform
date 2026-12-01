<template>
  <div
    class="boss-battle-arena"
    :class="{
      'screen-shake': isScreenShaking,
      'flash-red': isFlashRed,
      'flash-white': isFlashWhite
    }"
  >
    <!-- Background Dark Ambience & Particle Glow -->
    <div class="boss-bg-vignette"></div>

    <div class="battle-main-stage">
      <!-- ═══ TOP HUD: BOSS HP BAR (3 SEGMENTS) ═══ -->
      <div class="boss-top-hud">
        <div class="boss-identity-tag">
          <span class="boss-skull">⚔️</span>
          <div>
            <h2 class="boss-name">{{ bossName }}</h2>
            <span class="boss-subtitle">{{ bossTitle || 'Повелитель темных временных форм' }}</span>
          </div>
        </div>

        <!-- 3 HP Segments -->
        <div class="boss-hp-container">
          <div class="hp-label-row">
            <span class="hp-text">ЗДОРОВЬЕ БОССА (3 ЭТАПА)</span>
            <span class="hp-count">{{ bossHp }} / 3 HP</span>
          </div>
          <div class="boss-hp-segments">
            <div
              v-for="seg in 3"
              :key="seg"
              :class="['hp-segment', { active: seg <= bossHp, shattered: seg > bossHp }]"
            >
              <div class="hp-rune">{{ seg <= bossHp ? '💎' : '💀' }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- ═══ CENTER: GIANT ANIMATED BOSS CARD ═══ -->
      <div class="boss-center-display">
        <div class="boss-card-frame" :class="{ 'boss-slash-anim': isBossSlashing }">
          <!-- Boss Dark Aura -->
          <div class="boss-aura-glow"></div>

          <!-- Slash Animation Graphic (Sword Strike) -->
          <div v-if="isBossSlashing" class="slash-vfx">⚔️💥</div>

          <!-- Animated Dark Character Silhouette -->
          <div class="dark-lord-canvas">
            <!-- Menacing Dark Silhouette SVG with glowing eyes -->
            <svg class="dark-lord-svg" viewBox="0 0 200 240" fill="none" xmlns="http://www.w3.org/2000/svg">
              <!-- Dark Horns & Pauldrons -->
              <path d="M40 70 C20 40 10 10 35 15 C45 30 55 55 65 75 Z" fill="#0c0714" stroke="#7f1d1d" stroke-width="2"/>
              <path d="M160 70 C180 40 190 10 165 15 C155 30 145 55 135 75 Z" fill="#0c0714" stroke="#7f1d1d" stroke-width="2"/>
              <!-- Crown / Horn spikes -->
              <polygon points="100,20 115,50 85,50" fill="#450a0a" stroke="#b91c1c" stroke-width="1.5"/>
              <polygon points="75,30 90,60 65,60" fill="#310b10" stroke="#991b1b" stroke-width="1"/>
              <polygon points="125,30 135,60 110,60" fill="#310b10" stroke="#991b1b" stroke-width="1"/>
              <!-- Cloak & Body Silhouette -->
              <path d="M50 85 C30 120 15 180 10 240 L190 240 C185 180 170 120 150 85 C130 95 70 95 50 85 Z" fill="#08040d"/>
              <!-- Chest Armor Plate -->
              <path d="M70 100 L130 100 L115 160 L85 160 Z" fill="#180a22" stroke="#dc2626" stroke-width="1.5"/>
              <!-- Face Shroud -->
              <path d="M68 65 C68 40 132 40 132 65 C132 95 68 95 68 65 Z" fill="#050208"/>
              <!-- Glowing Red Menacing Eyes -->
              <ellipse cx="85" cy="68" rx="8" ry="4" fill="#ef4444" class="eye-glow"/>
              <ellipse cx="115" cy="68" rx="8" ry="4" fill="#ef4444" class="eye-glow"/>
              <circle cx="85" cy="68" r="3" fill="#fef2f2"/>
              <circle cx="115" cy="68" r="3" fill="#fef2f2"/>
            </svg>
            <div class="boss-emoji-badge">{{ bossEmoji }}</div>
          </div>

          <!-- Round Tag on Card -->
          <div class="card-bottom-banner">
            <span class="round-counter-pill">РАУНД {{ currentRoundIndex }} ИЗ 3</span>
          </div>
        </div>
      </div>

      <!-- ═══ QTE PROMPT & COUNTDOWN TIMER ═══ -->
      <div v-if="!battleOver" class="qte-challenge-box">
        <!-- Target prompt / word -->
        <div class="qte-header-meta">
          <span class="qte-round-badge">⚡ ЭТАП {{ currentRoundIndex }}</span>
          <span class="qte-type-label">{{ currentRound.type === 'builder' ? 'Соберите фразу защиты' : 'Быстрый удар картой' }}</span>
        </div>
        <h3 class="qte-prompt">{{ currentRound.prompt }}</h3>

        <!-- Countdown Timer Bar -->
        <div class="qte-timer-wrap">
          <div class="timer-bar-track">
            <div
              class="timer-bar-fill"
              :style="{ width: timerPercent + '%' }"
              :class="{ 'timer-critical': timerPercent < 35 }"
            ></div>
          </div>
          <span class="timer-seconds-badge">{{ (timeLeft / 10).toFixed(1) }}s</span>
        </div>

        <!-- ═══ ANSWER CARDS: CHOICE OR BUILDER ═══ -->
        <!-- Mode A: Choice Cards -->
        <div v-if="currentRound.type !== 'builder'" class="battle-cards-row">
          <button
            v-for="(opt, idx) in currentRound.options"
            :key="idx"
            :class="[
              'ccg-choice-card',
              {
                'card-selected': selectedAnswer === opt,
                'card-disabled': answeringLocked
              }
            ]"
            :disabled="answeringLocked"
            @click="handleSelectChoice(opt)"
          >
            <div class="choice-gem">{{ idx + 1 }}</div>
            <div class="choice-label">{{ opt }}</div>
            <div class="card-edge-glow"></div>
          </button>
        </div>

        <!-- Mode B: Builder Cards (Sentence Builder) -->
        <div v-else class="builder-battle-area">
          <!-- Dropzone -->
          <div class="builder-stage-slot">
            <span v-if="builderTokens.length === 0" class="slot-placeholder">
              Нажимайте на карты слов внизу, чтобы выстроить контратаку
            </span>
            <button
              v-for="(tok, idx) in builderTokens"
              :key="idx"
              class="ccg-token-card played-token"
              :disabled="answeringLocked"
              @click="removeBuilderToken(idx)"
            >
              {{ tok }} ✕
            </button>
          </div>

          <!-- Word cards in hand -->
          <div class="builder-hand-cards">
            <button
              v-for="(tok, idx) in availableTokens"
              :key="idx"
              class="ccg-token-card hand-token"
              :disabled="answeringLocked"
              @click="addBuilderToken(tok, idx)"
            >
              {{ tok }}
            </button>
          </div>

          <!-- Strike Button for Builder -->
          <button
            class="strike-now-btn"
            :disabled="builderTokens.length === 0 || answeringLocked"
            @click="submitBuilderAnswer"
          >
            ⚔️ НАНЕСТИ УДАР
          </button>
        </div>
      </div>

      <!-- ═══ BATTLE RESULTS (WIN OR RETREAT) ═══ -->
      <div v-else class="battle-outcome-modal">
        <div v-if="battleWon" class="victory-plate">
          <div class="trophy-vfx">🏆👑</div>
          <h2 class="victory-title">БОСС ПОВЕРЖЕН!</h2>
          <p class="victory-sub">Вы блестяще отразили все 3 темные атаки и покорили вершину ранга {{ level }}!</p>
          <div class="victory-xp-pill">+100 XP ПОЛУЧЕНО</div>
          <button class="ccg-btn ccg-btn-gold victory-continue" @click="$emit('close', 'win')">
            ТРИУМФ: ПРОДОЛЖИТЬ НА КАРТЕ ➔
          </button>
        </div>
      </div>

      <!-- ═══ BOTTOM HUD: PLAYER LIVES & CONTROLS ═══ -->
      <footer class="player-bottom-hud">
        <div class="player-hud-left">
          <button class="retreat-btn" @click="$emit('close', 'retreat')">
            🏳️ Отступить
          </button>
        </div>

        <!-- Player Hearts from Global HUD -->
        <div class="player-hearts-display">
          <span class="hearts-label">ЖИЗНИ ГЕРОЯ:</span>
          <div class="hearts-pod">
            <span
              v-for="i in 5"
              :key="i"
              :class="['hud-heart', { 'heart-empty': i > playerLives }]"
            >❤️</span>
          </div>
        </div>

        <div class="player-hud-right">
          <span class="round-status-pill">HP БОССА: {{ bossHp }}/3</span>
        </div>
      </footer>
    </div>

    <!-- ═══ REVIVAL MODAL (ДЕНЬ 17: ВОСКРЕШЕНИЕ ПРИ 0 ЖИЗНЕЙ) ═══ -->
    <div v-if="showRevivalModal" class="revival-modal-overlay">
      <div class="revival-card-box">
        <div class="revival-skull">💀</div>
        <h3 class="revival-title">Вы пали в бою с Тёмным Владыкой!</h3>
        <p class="revival-desc">
          Ваши сердечки исчерпаны. Не дайте тьме поглотить ваши знания! Воспользуйтесь
          алтарем воскрешения, чтобы вернуть жизнь и продолжить битву.
        </p>

        <div class="revival-actions">
          <button class="revival-btn btn-tictactoe" @click="handleReviveViaGame">
            🎮 Сыграть в «Крестики-нолики» (Бесплатно)
          </button>
          <button
            class="revival-btn btn-xp"
            :disabled="playerXp < 50"
            @click="handleReviveViaXp"
          >
            ❤️ Воскреснуть за 50 XP (Баланс: {{ playerXp }} XP)
          </button>
          <button class="revival-btn btn-surrender" @click="$emit('close', 'lose')">
            Завершить бой и отступить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'

const props = defineProps({
  bossId: { type: Number, default: null },
  level: { type: String, default: 'A1' },
  bossName: { type: String, default: 'Grammar Goblin' },
  bossTitle: { type: String, default: 'Хранитель базовых слов' },
  bossEmoji: { type: String, default: '👹' },
  playerLives: { type: Number, default: 5 },
  playerXp: { type: Number, default: 120 },
  initialRounds: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['close', 'answer', 'refill-xp', 'open-tictactoe', 'update-lives'])

// Fallback rounds in case backend didn't supply them
const defaultRounds = computed(() => {
  if (props.initialRounds && props.initialRounds.length >= 3) {
    return props.initialRounds
  }
  return [
    {
      round: 1,
      type: 'choice',
      prompt: 'Раунд 1: Быстрый перевод глагола «to run»!',
      options: ['бежать', 'прыгать', 'плыть', 'лететь'],
      correct_answer: 'бежать',
      time_limit: 4.5
    },
    {
      round: 2,
      type: 'builder',
      prompt: 'Раунд 2: Соберите щит: [I / am / not / afraid]',
      options: ['I', 'am', 'not', 'afraid', 'scared'],
      correct_answer: 'I am not afraid',
      time_limit: 5.0
    },
    {
      round: 3,
      type: 'choice',
      prompt: 'Раунд 3: Добивающий удар! Форма to be: They ___ victorious!',
      options: ['are', 'is', 'am', 'be'],
      correct_answer: 'are',
      time_limit: 4.0
    }
  ]
})

const currentRoundIndex = ref(1)
const bossHp = ref(3)
const battleOver = ref(false)
const battleWon = ref(false)

const currentRound = computed(() => {
  const list = defaultRounds.value
  return list[currentRoundIndex.value - 1] || list[0]
})

// Timer state
const timerDurationTicks = computed(() => Math.round((currentRound.value.time_limit || 5.0) * 10))
const timeLeft = ref(50)
let timerInterval = null

const timerPercent = computed(() => {
  if (!timerDurationTicks.value) return 100
  return Math.max(0, (timeLeft.value / timerDurationTicks.value) * 100)
})

// Exercise interactive state
const selectedAnswer = ref('')
const answeringLocked = ref(false)
const builderTokens = ref([])
const availableTokens = ref([])

// VFX states
const isScreenShaking = ref(false)
const isBossSlashing = ref(false)
const isFlashRed = ref(false)
const isFlashWhite = ref(false)
const showRevivalModal = ref(false)

const startRoundTimer = () => {
  clearInterval(timerInterval)
  timeLeft.value = timerDurationTicks.value
  answeringLocked.value = false
  selectedAnswer.value = ''

  if (currentRound.value.type === 'builder') {
    builderTokens.value = []
    availableTokens.value = [...(currentRound.value.options || [])]
  }

  timerInterval = setInterval(() => {
    if (timeLeft.value <= 0) {
      clearInterval(timerInterval)
      handleTimeout()
      return
    }
    timeLeft.value--
  }, 100)
}

const triggerVfx = (type) => {
  if (type === 'hit') {
    isBossSlashing.value = true
    isFlashWhite.value = true
    isScreenShaking.value = true
    setTimeout(() => {
      isBossSlashing.value = false
      isFlashWhite.value = false
      isScreenShaking.value = false
    }, 600)
  } else if (type === 'miss') {
    isFlashRed.value = true
    isScreenShaking.value = true
    setTimeout(() => {
      isFlashRed.value = false
      isScreenShaking.value = false
    }, 650)
  }
}

const handleSelectChoice = (opt) => {
  if (answeringLocked.value) return
  selectedAnswer.value = opt
  submitAnswerToBackend(opt)
}

const addBuilderToken = (token, idx) => {
  if (answeringLocked.value) return
  builderTokens.value.push(token)
  availableTokens.value.splice(idx, 1)
}

const removeBuilderToken = (idx) => {
  if (answeringLocked.value) return
  const token = builderTokens.value.splice(idx, 1)[0]
  availableTokens.value.push(token)
}

const submitBuilderAnswer = () => {
  if (answeringLocked.value || builderTokens.value.length === 0) return
  const phrase = builderTokens.value.join(' ')
  submitAnswerToBackend(phrase)
}

const handleTimeout = () => {
  submitAnswerToBackend('__TIMEOUT__')
}

const submitAnswerToBackend = async (userAnswer) => {
  answeringLocked.value = true
  clearInterval(timerInterval)

  const spentSec = ((timerDurationTicks.value - timeLeft.value) / 10).toFixed(2)
  const token = localStorage.getItem('token')
  const headers = { 'Content-Type': 'application/json' }
  if (token) headers['Authorization'] = `Bearer ${token}`

  try {
    const API_BASE = import.meta.env.VITE_API_URL || (import.meta.env.PROD ? '' : 'http://localhost:8000')
    const res = await fetch(`${API_BASE}/api/boss/check`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        boss_id: props.bossId,
        level: props.level,
        round_index: currentRoundIndex.value,
        user_answer: userAnswer,
        time_spent: parseFloat(spentSec)
      })
    })

    const data = await res.json()
    emit('answer', data)

    if (data.is_round_success) {
      // SUCCESSFUL STRIKE ON BOSS
      triggerVfx('hit')
      bossHp.value = Math.max(0, bossHp.value - 1)

      if (data.is_victory || currentRoundIndex.value >= 3) {
        // VICTORY!
        setTimeout(() => {
          battleOver.value = true
          battleWon.value = true
        }, 800)
      } else {
        // NEXT ROUND
        setTimeout(() => {
          currentRoundIndex.value++
          startRoundTimer()
        }, 900)
      }
    } else {
      // FAILURE (MISS OR TIMEOUT)
      triggerVfx('miss')
      emit('update-lives', data.lives_left)

      if (data.lives_left <= 0) {
        setTimeout(() => {
          showRevivalModal.value = true
        }, 700)
      } else {
        // Repeat round or proceed with penalty
        setTimeout(() => {
          startRoundTimer()
        }, 800)
      }
    }
  } catch (err) {
    console.error('Ошибка проверки босса:', err)
    startRoundTimer()
  }
}

// Revival actions
const handleReviveViaGame = () => {
  showRevivalModal.value = false
  emit('open-tictactoe')
}

const handleReviveViaXp = () => {
  showRevivalModal.value = false
  emit('refill-xp')
  startRoundTimer()
}

// Watch for player lives reaching 0 externally
watch(() => props.playerLives, (newLives) => {
  if (newLives <= 0 && !battleWon.value) {
    showRevivalModal.value = true
  }
})

onMounted(() => {
  startRoundTimer()
})

onUnmounted(() => {
  clearInterval(timerInterval)
})
</script>

<style scoped>
.boss-battle-arena {
  position: fixed;
  inset: 0;
  z-index: 600;
  background: radial-gradient(ellipse at 50% 30%, #200b14 0%, #10050a 55%, #050204 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  user-select: none;
}

/* Background vignette */
.boss-bg-vignette {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at center, transparent 30%, rgba(0, 0, 0, 0.85) 100%);
  pointer-events: none;
}

.battle-main-stage {
  width: 100%;
  max-width: 860px;
  min-height: 94vh;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 20px 24px 16px;
  position: relative;
  z-index: 5;
}

/* ═══ TOP HUD: BOSS HP BAR ═══ */
.boss-top-hud {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: rgba(20, 8, 14, 0.9);
  border: 1.5px solid #7f1d1d;
  border-radius: 16px;
  padding: 12px 20px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.7);
}

.boss-identity-tag {
  display: flex;
  align-items: center;
  gap: 12px;
}
.boss-skull { font-size: 28px; }
.boss-name {
  font-size: 20px;
  font-weight: 900;
  color: #fecaca;
  text-shadow: 0 0 15px rgba(239, 68, 68, 0.6);
  line-height: 1.2;
}
.boss-subtitle {
  font-size: 11px;
  color: #f87171;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.boss-hp-container {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 6px;
}
.hp-label-row {
  display: flex;
  gap: 10px;
  font-size: 11px;
  font-weight: 800;
  color: #fca5a5;
  letter-spacing: 1px;
}
.hp-count { color: #ef4444; }

.boss-hp-segments {
  display: flex;
  gap: 8px;
}
.hp-segment {
  width: 50px;
  height: 18px;
  border-radius: 6px;
  background: rgba(239, 68, 68, 0.2);
  border: 1.5px solid #7f1d1d;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}
.hp-segment.active {
  background: linear-gradient(90deg, #dc2626, #ef4444);
  border-color: #f87171;
  box-shadow: 0 0 12px rgba(239, 68, 68, 0.7);
}
.hp-segment.shattered {
  background: #1c0a0f;
  border-color: #3b0e14;
  opacity: 0.4;
}
.hp-rune { font-size: 10px; }

/* ═══ CENTER: GIANT ANIMATED BOSS CARD ═══ */
.boss-center-display {
  display: flex;
  justify-content: center;
  align-items: center;
  margin: 12px 0;
}

.boss-card-frame {
  width: 250px;
  height: 290px;
  background: linear-gradient(180deg, #1f0b12 0%, #100408 60%, #080204 100%);
  border: 3px solid #dc2626;
  border-radius: 20px;
  box-shadow: 0 0 50px rgba(220, 38, 38, 0.65), 0 0 100px rgba(88, 28, 135, 0.45);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
  padding: 16px 14px 10px;
  position: relative;
  animation: dark-lord-float 3s infinite ease-in-out;
}

@keyframes dark-lord-float {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-8px) scale(1.02); }
}

.boss-aura-glow {
  position: absolute;
  inset: -10px;
  border-radius: 26px;
  background: radial-gradient(circle, rgba(220, 38, 38, 0.25) 0%, transparent 70%);
  pointer-events: none;
  animation: pulse-aura 2.5s infinite alternate;
}
@keyframes pulse-aura {
  from { opacity: 0.5; }
  to { opacity: 1; }
}

.dark-lord-canvas {
  width: 170px;
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.dark-lord-svg {
  width: 100%;
  height: 100%;
  filter: drop-shadow(0 0 14px rgba(220, 38, 38, 0.7));
}

.eye-glow {
  animation: eye-pulsate 1.5s infinite alternate;
}
@keyframes eye-pulsate {
  from { fill: #ef4444; filter: drop-shadow(0 0 4px #ef4444); }
  to { fill: #fca5a5; filter: drop-shadow(0 0 10px #f87171); }
}

.boss-emoji-badge {
  position: absolute;
  bottom: 0px;
  right: 10px;
  font-size: 32px;
  filter: drop-shadow(0 0 8px rgba(0,0,0,0.8));
}

.card-bottom-banner {
  z-index: 5;
}
.round-counter-pill {
  background: #7f1d1d;
  color: #fff;
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 1px;
  padding: 3px 12px;
  border-radius: 999px;
  box-shadow: 0 0 10px rgba(220, 38, 38, 0.6);
}

/* Slash effect */
.slash-vfx {
  position: absolute;
  font-size: 72px;
  z-index: 20;
  animation: slash-fly 0.5s ease-out forwards;
}
@keyframes slash-fly {
  0% { transform: scale(0.4) rotate(-30deg); opacity: 0; }
  50% { transform: scale(1.3) rotate(15deg); opacity: 1; }
  100% { transform: scale(1.6) rotate(35deg); opacity: 0; }
}

/* ═══ QTE PROMPT & TIMER ═══ */
.qte-challenge-box {
  background: rgba(18, 8, 14, 0.95);
  border: 1.5px solid #4a151b;
  border-radius: 18px;
  padding: 16px 20px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.6);
}

.qte-header-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.qte-round-badge {
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid rgba(239, 68, 68, 0.4);
  color: #fca5a5;
  font-size: 11px;
  font-weight: 800;
  padding: 2px 10px;
  border-radius: 999px;
}
.qte-type-label {
  font-size: 12px;
  color: #f87171;
  font-weight: 700;
}

.qte-prompt {
  font-size: 20px;
  font-weight: 900;
  color: #fff;
  text-align: center;
  margin-bottom: 14px;
}

/* Countdown Bar */
.qte-timer-wrap {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}
.timer-bar-track {
  flex: 1;
  height: 10px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 999px;
  overflow: hidden;
}
.timer-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #10b981 0%, #f59e0b 60%, #ef4444 100%);
  border-radius: 999px;
  transition: width 0.1s linear;
}
.timer-bar-fill.timer-critical {
  background: linear-gradient(90deg, #ef4444, #dc2626);
  animation: timer-flash 0.35s infinite;
}
@keyframes timer-flash {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
.timer-seconds-badge {
  font-size: 13px;
  font-weight: 900;
  color: #fca5a5;
  min-width: 42px;
  text-align: right;
}

/* ═══ CHOICE CARDS ═══ */
.battle-cards-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px;
}

.ccg-choice-card {
  background: linear-gradient(135deg, #1f0d16 0%, #11050a 100%);
  border: 2px solid #57161f;
  border-radius: 14px;
  padding: 14px 16px;
  display: flex;
  align-items: center;
  gap: 12px;
  color: #fff;
  font-size: 15px;
  font-weight: 800;
  cursor: pointer;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.5);
  transition: all 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  position: relative;
  overflow: hidden;
}

.ccg-choice-card:hover:not(:disabled) {
  transform: translateY(-4px) scale(1.04);
  border-color: #ef4444;
  box-shadow: 0 12px 28px rgba(239, 68, 68, 0.45);
}

.choice-gem {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: rgba(239, 68, 68, 0.25);
  border: 1px solid #ef4444;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 900;
  color: #fca5a5;
}

.choice-label {
  flex: 1;
  text-align: left;
}

/* ═══ BUILDER CARDS ═══ */
.builder-battle-area {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.builder-stage-slot {
  min-height: 56px;
  background: rgba(10, 4, 8, 0.85);
  border: 2px dashed #7f1d1d;
  border-radius: 12px;
  padding: 8px 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.slot-placeholder {
  color: #94a3b8;
  font-size: 12px;
  width: 100%;
  text-align: center;
}

.ccg-token-card {
  padding: 8px 14px;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 800;
  cursor: pointer;
  border: 1.5px solid #7f1d1d;
  background: #250f16;
  color: #fff;
  transition: all 0.2s;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
}
.ccg-token-card:hover:not(:disabled) {
  transform: translateY(-2px) scale(1.05);
  border-color: #ef4444;
}

.played-token {
  background: #dc2626;
  border-color: #fca5a5;
  color: #fff;
}

.builder-hand-cards {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
}

.strike-now-btn {
  background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%);
  color: #fff;
  border: 1.5px solid #fca5a5;
  padding: 10px 0;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 900;
  letter-spacing: 1px;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 6px 18px rgba(220, 38, 38, 0.5);
}
.strike-now-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(220, 38, 38, 0.7);
}
.strike-now-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* ═══ VICTORY PLATE ═══ */
.battle-outcome-modal {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 30px 0;
}
.victory-plate {
  background: rgba(20, 8, 14, 0.95);
  border: 2px solid #f59e0b;
  border-radius: 20px;
  padding: 36px 30px;
  text-align: center;
  max-width: 500px;
  box-shadow: 0 0 40px rgba(245, 158, 11, 0.5);
}
.trophy-vfx { font-size: 64px; margin-bottom: 12px; }
.victory-title { font-size: 28px; font-weight: 900; color: #fbbf24; margin-bottom: 8px; }
.victory-sub { font-size: 14px; color: #cbd5e1; margin-bottom: 18px; line-height: 1.5; }
.victory-xp-pill {
  display: inline-block;
  background: rgba(245, 158, 11, 0.2);
  border: 1px solid #f59e0b;
  color: #fde68a;
  padding: 6px 18px;
  border-radius: 999px;
  font-weight: 900;
  font-size: 15px;
  margin-bottom: 22px;
}
.victory-continue { width: 100%; padding: 14px 0; }

/* ═══ BOTTOM HUD ═══ */
.player-bottom-hud {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px 0;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.retreat-btn {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.15);
  color: #94a3b8;
  padding: 8px 14px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s;
}
.retreat-btn:hover {
  background: rgba(239, 68, 68, 0.2);
  color: #fca5a5;
}

.player-hearts-display {
  display: flex;
  align-items: center;
  gap: 10px;
}
.hearts-label {
  font-size: 11px;
  font-weight: 800;
  color: #fca5a5;
  letter-spacing: 0.5px;
}
.hearts-pod {
  display: flex;
  gap: 4px;
}
.hud-heart { font-size: 22px; }
.hud-heart.heart-empty { filter: grayscale(1) opacity(0.3); }

.round-status-pill {
  font-size: 11px;
  font-weight: 900;
  color: #f87171;
  background: rgba(239, 68, 68, 0.15);
  padding: 4px 10px;
  border-radius: 8px;
}

/* ═══ REVIVAL MODAL (ДЕНЬ 17) ═══ */
.revival-modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 700;
  background: rgba(0, 0, 0, 0.88);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  backdrop-filter: blur(8px);
}

.revival-card-box {
  background: #170910;
  border: 2px solid #ef4444;
  border-radius: 20px;
  padding: 32px 28px;
  max-width: 460px;
  text-align: center;
  box-shadow: 0 0 50px rgba(239, 68, 68, 0.5);
  animation: pop-enter 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes pop-enter {
  from { transform: scale(0.85); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}

.revival-skull { font-size: 54px; margin-bottom: 8px; }
.revival-title { font-size: 22px; font-weight: 900; color: #fecaca; margin-bottom: 10px; }
.revival-desc { font-size: 13px; color: #94a3b8; line-height: 1.55; margin-bottom: 22px; }

.revival-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.revival-btn {
  padding: 12px 18px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}
.btn-tictactoe {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4);
}
.btn-xp {
  background: linear-gradient(135deg, #f59e0b, #d97706);
  color: #1e1300;
}
.btn-xp:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-surrender {
  background: rgba(255, 255, 255, 0.08);
  color: #cbd5e1;
}

/* ═══ SCREEN SHAKE & FLASH VFX ═══ */
.screen-shake {
  animation: arena-shake 0.5s cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
}
@keyframes arena-shake {
  10%, 90% { transform: translate3d(-3px, 0, 0); }
  20%, 80% { transform: translate3d(5px, 0, 0); }
  30%, 50%, 70% { transform: translate3d(-6px, 0, 0); }
  40%, 60% { transform: translate3d(6px, 0, 0); }
}

.flash-red {
  animation: flash-red-anim 0.65s ease;
}
@keyframes flash-red-anim {
  0% { box-shadow: inset 0 0 0 rgba(239, 68, 68, 0); }
  30% { box-shadow: inset 0 0 140px rgba(239, 68, 68, 0.85); background: rgba(50, 0, 0, 0.5); }
  100% { box-shadow: inset 0 0 0 rgba(239, 68, 68, 0); }
}

.flash-white {
  animation: flash-white-anim 0.5s ease;
}
@keyframes flash-white-anim {
  0% { filter: brightness(1); }
  40% { filter: brightness(2.2); }
  100% { filter: brightness(1); }
}

@media (max-width: 600px) {
  .battle-cards-row { grid-template-columns: 1fr; }
  .boss-card-frame { width: 200px; height: 240px; }
  .dark-lord-canvas { width: 140px; height: 160px; }
}
</style>
