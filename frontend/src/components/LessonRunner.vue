<template>
  <div class="lesson-runner">
    <!-- Top HUD bar -->
    <header class="hud-bar">
      <button class="hud-close-btn" @click="$emit('exit')" title="Покинуть урок">✕</button>
      <div class="hud-progress-wrap">
        <div class="hud-progress-bar">
          <div class="hud-progress-fill" :style="{ width: progressPercent + '%' }"></div>
        </div>
        <span class="hud-progress-text">{{ currentIndex + 1 }} / {{ total }}</span>
      </div>
      <div class="hud-lives" :class="{ 'shake-anim': heartShaking }">
        <span
          v-for="i in 5"
          :key="i"
          :class="['hud-heart', { 'heart-empty': i > lives, 'heart-lost': lostHeartIndex === i }]"
          :title="`Жизнь ${i}/5`"
        >❤️</span>
      </div>
    </header>

    <!-- ══════════════════════════════════════════════════════════
         EXERCISE WORKSPACE
         ══════════════════════════════════════════════════════════ -->
    <section v-if="!finished && question" class="exercise-container">
      <div class="exercise-type-tag">
        <span class="tag-rune">⚜</span>
        <span>{{ formatType(question.question_type) }}</span>
        <span class="tag-rune">⚜</span>
      </div>
      <h2 class="exercise-prompt">{{ question.prompt }}</h2>

      <!-- ── 1. SPELLING / WRITTEN TRANSLATION (KEYBOARD INPUT) ── -->
      <div
        v-if="question.question_type === 'spelling' || question.question_type === 'writing'"
        class="spelling-container"
      >
        <div class="spelling-card-box">
          <div class="spelling-word-ru">«{{ question.russian_word || question.prompt }}»</div>
          <button
            v-if="question.correct_answer"
            class="btn-audio"
            type="button"
            @click="$emit('speak', question.correct_answer, 0.85)"
            title="Прослушать подсказку произношения"
          >
            🔊 Прослушать подсказку
          </button>
        </div>
        <div class="spelling-input-row">
          <input
            ref="spellingInputRef"
            type="text"
            :value="selectedAnswer"
            placeholder="Введите перевод фразы или слово по-английски..."
            class="spelling-input-field"
            :disabled="!!checkResult && checkResult.is_correct"
            @input="$emit('select-choice', $event.target.value)"
            @keyup.enter="canCheck && !checkResult && $emit('submit-answer')"
            autofocus
          />
        </div>
        <div v-if="question.hint" class="exercise-hint-box">
          <span class="hint-icon">💡</span>
          <span>{{ question.hint }}</span>
        </div>
      </div>

      <!-- ── 2. TAVERN NPC DIALOGUE (A1-A2 CHOICES / B1-C1 TYPING) ── -->
      <div
        v-else-if="question.question_type === 'dialogue'"
        class="dialogue-container"
      >
        <!-- Tavern NPC Speech Plate -->
        <div class="npc-dialogue-plate">
          <div class="npc-avatar-gem">
            <span class="npc-avatar-char">{{ question.npc_avatar || '🧙‍♂️' }}</span>
          </div>
          <div class="npc-speech-bubble">
            <div class="npc-header-row">
              <span class="npc-name">{{ question.npc_name || 'Гримток (Трактирщик)' }}</span>
              <button
                class="btn-npc-audio"
                type="button"
                @click="$emit('speak', question.npc_speech || question.prompt, 1.0)"
                title="Озвучить реплику персонажа"
              >
                🔊 Озвучить
              </button>
            </div>
            <p class="npc-speech-text">«{{ question.npc_speech || question.prompt }}»</p>
          </div>
        </div>

        <!-- Mode A: Multiple Choice Responses (A1–A2) -->
        <div v-if="parsedOptions.length > 0" class="dialogue-choices-grid">
          <button
            v-for="(opt, idx) in parsedOptions"
            :key="idx"
            type="button"
            :class="['dialogue-choice-card', { selected: selectedAnswer === opt }]"
            :disabled="!!checkResult && checkResult.is_correct"
            @click="$emit('select-choice', opt)"
          >
            <span class="choice-num">{{ idx + 1 }}</span>
            <span class="dialogue-reply-text">«{{ opt }}»</span>
          </button>
        </div>

        <!-- Mode B: Open Written Keyboard Input (B1–C1 & Advanced) -->
        <div v-else class="dialogue-input-wrap">
          <input
            type="text"
            :value="selectedAnswer"
            placeholder="Введите ответную реплику на английском языке..."
            class="dialogue-input-field"
            :disabled="!!checkResult && checkResult.is_correct"
            @input="$emit('select-choice', $event.target.value)"
            @keyup.enter="canCheck && !checkResult && $emit('submit-answer')"
            autofocus
          />
        </div>
      </div>

      <!-- ── 3. SENTENCE BUILDER (EXPANDED WORD TOKEN BANK) ── -->
      <div v-else-if="question.question_type === 'builder'" class="builder-container">
        <div class="builder-dropzone">
          <span v-if="builderTokens.length === 0" class="builder-hint">
            Кликайте по словам внизу, чтобы составить фразу
          </span>
          <button
            v-for="(token, idx) in builderTokens"
            :key="idx"
            type="button"
            class="token-chip selected-token"
            :disabled="!!checkResult && checkResult.is_correct"
            @click="$emit('remove-token', idx)"
          >
            {{ token }} ✕
          </button>
        </div>
        <div class="builder-bank">
          <button
            v-for="(token, idx) in availableTokens"
            :key="idx"
            type="button"
            class="token-chip bank-token"
            :disabled="!!checkResult && checkResult.is_correct"
            @click="$emit('add-token', token, idx)"
          >
            {{ token }}
          </button>
        </div>
      </div>

      <!-- ── 4. WORD MATCH: MAGICAL SVG LINE DRAWING ── -->
      <div v-else-if="question.question_type === 'match'" class="match-interactive-board" ref="matchBoardRef">
        <!-- SVG Canvas Overlay for Golden Magical Lines -->
        <svg class="match-svg-canvas">
          <defs>
            <filter id="gold-line-glow" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="3.5" result="glow" />
              <feMerge>
                <feMergeNode in="glow" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
            <filter id="emerald-glow" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="4" result="glow" />
              <feMerge>
                <feMergeNode in="glow" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          <!-- Permanently connected correct lines -->
          <line
            v-for="line in drawnLines"
            :key="line.key"
            :x1="line.x1"
            :y1="line.y1"
            :x2="line.x2"
            :y2="line.y2"
            class="svg-line-completed"
          />

          <!-- Active Dragging Line -->
          <line
            v-if="isDragging && dragStart"
            :x1="dragStart.x"
            :y1="dragStart.y"
            :x2="dragCurrent.x"
            :y2="dragCurrent.y"
            class="svg-line-dragging"
          />

          <!-- Temporary Red Flash on Mismatch -->
          <line
            v-if="flashErrorLine"
            :x1="flashErrorLine.x1"
            :y1="flashErrorLine.y1"
            :x2="flashErrorLine.x2"
            :y2="flashErrorLine.y2"
            class="svg-line-error"
          />
        </svg>

        <p class="match-instructions">Зажмите слово слева и протяните золотую линию к переводу справа:</p>

        <!-- Columns Grid -->
        <div class="match-columns-grid">
          <!-- Left Column (English words) -->
          <div class="match-col left-col">
            <div
              v-for="key in matchLeftKeys"
              :key="key"
              :ref="el => setLeftItemRef(key, el)"
              :class="['match-pill-card', {
                'is-matched': matchedPairs.has(key),
                'is-active': draggingKey === key || selectedMatchKey === key,
                'is-shaking': matchShakeKey === key
              }]"
              @mousedown="startDragLeft(key, $event)"
              @touchstart.prevent="startTouchLeft(key, $event)"
              @click="clickSelectLeft(key)"
            >
              <span class="match-word-text">{{ key }}</span>
              <span class="match-connector-pin pin-right">✦</span>
            </div>
          </div>

          <!-- Right Column (Russian translations) -->
          <div class="match-col right-col">
            <div
              v-for="val in matchRightValues"
              :key="val"
              :ref="el => setRightItemRef(val, el)"
              :class="['match-pill-card', {
                'is-matched': matchedValuesSet.has(val),
                'is-active': selectedMatchVal === val,
                'is-shaking': matchShakeVal === val
              }]"
              @mouseup="endDragRight(val, $event)"
              @click="clickSelectRight(val)"
            >
              <span class="match-connector-pin pin-left">✦</span>
              <span class="match-word-text">{{ val }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- ── 5. MULTIPLE CHOICE / LISTENING ── -->
      <div v-else-if="question.question_type === 'choice' || question.question_type === 'listening'" class="choice-container">
        <!-- Audio player controls if listening question -->
        <div v-if="question.question_type === 'listening'" class="audio-player-box">
          <div class="audio-controls">
            <button class="btn btn-audio" type="button" @click="$emit('speak', question.prompt, 1.0)">
              🔊 Воспроизвести (1.0x)
            </button>
            <button class="btn btn-audio btn-slow" type="button" @click="$emit('speak', question.prompt, 0.75)">
              🐢 Замедленно (0.75x)
            </button>
          </div>
        </div>
        <div class="choice-grid">
          <button
            v-for="(opt, idx) in parsedOptions"
            :key="idx"
            type="button"
            :class="['choice-card', { selected: selectedAnswer === opt }]"
            :disabled="!!checkResult && checkResult.is_correct"
            @click="$emit('select-choice', opt)"
          >
            <span class="choice-num">{{ idx + 1 }}</span>
            <span class="choice-text">{{ opt }}</span>
          </button>
        </div>
      </div>
    </section>

    <!-- ══════════════════════════════════════════════════════════
         LESSON SUMMARY SCREEN (DYNAMIC XP BREAKDOWN)
         ══════════════════════════════════════════════════════════ -->
    <section v-else-if="finished" class="summary-container">
      <div class="summary-card">
        <div class="summary-trophy">🏆</div>
        <h2 class="summary-title">Испытание успешно завершено!</h2>
        <p class="summary-sub">Колода пройдена, опыт и реликвии занесены в летопись гильдии.</p>

        <!-- Dynamic XP Calculation Breakdown -->
        <div class="summary-xp-breakdown">
          <div class="breakdown-row">
            <span class="breakdown-label">⚜ Базовый опыт колоды:</span>
            <span class="breakdown-val base-val">+{{ baseXp }} XP</span>
          </div>
          <div class="breakdown-row">
            <span class="breakdown-label">💔 Штраф за ранения ({{ 5 - lives }} потеряно сердец):</span>
            <span class="breakdown-val penalty-val">{{ penaltyXp > 0 ? '-' + penaltyXp : '0' }} XP</span>
          </div>
          <div class="breakdown-divider"></div>
          <div class="breakdown-row total-row">
            <span class="breakdown-label">🏆 ИТОГОВЫЙ ОПЫТ ({{ lives }}/5 ❤️):</span>
            <span class="breakdown-val total-val">+{{ earnedXp }} XP</span>
          </div>
        </div>

        <!-- Mini Stats Grid -->
        <div class="summary-stats-row">
          <div class="sum-box">
            <span class="sum-icon">⭐</span>
            <span class="sum-val">+{{ earnedXp }} XP</span>
            <span class="sum-lbl">Получено опыта</span>
          </div>
          <div class="sum-box">
            <span class="sum-icon">🔥</span>
            <span class="sum-val">{{ streakDays }} дн.</span>
            <span class="sum-lbl">Серия активности</span>
          </div>
          <div class="sum-box">
            <span class="sum-icon">❤️</span>
            <span class="sum-val">{{ lives }} / 5</span>
            <span class="sum-lbl">Сохранено жизней</span>
          </div>
        </div>

        <div v-if="newAchievements.length > 0" class="new-achievements-banner">
          <div class="ach-badge-icon">🎖️</div>
          <div>
            <strong>Получено новое достижение!</strong>
            <div v-for="ach in newAchievements" :key="ach" class="ach-name">«{{ ach }}»</div>
          </div>
        </div>

        <div class="summary-actions">
          <button class="btn-summary-continue" type="button" @click="$emit('finish')">
            <span>⚜ Вернуться к столу с картами</span>
            <span>➔</span>
          </button>
        </div>
      </div>
    </section>

    <!-- ══════════════════════════════════════════════════════════
         BOTTOM FEEDBACK SHEET & STRICT PROGRESSION BUTTONS
         ══════════════════════════════════════════════════════════ -->
    <footer v-if="!finished" class="bottom-hud-footer" :class="feedbackClass">
      <div class="bottom-footer-container">
        <!-- Feedback text -->
        <div v-if="checkResult" class="feedback-info">
          <span class="feedback-icon">{{ checkResult.is_correct ? '🎉' : '❌' }}</span>
          <div class="feedback-texts">
            <strong class="feedback-title">
              {{ checkResult.is_correct ? 'Правильно! Заклинание сработало!' : 'Ошибка! Потеряно 1 ❤️' }}
            </strong>
            <p class="feedback-detail">{{ checkResult.message }}</p>
          </div>
        </div>
        <div v-else class="feedback-placeholder">
          <span>{{ question?.question_type === 'match' ? 'Соедините пары слов золотыми линиями' : 'Введите или выберите верный ответ' }}</span>
        </div>

        <!-- Progression Action Buttons -->
        <div class="feedback-action">
          <!-- 1. Check Answer Button -->
          <button
            v-if="!checkResult"
            type="button"
            class="btn-footer-action btn-check"
            :disabled="!canCheck"
            @click="$emit('submit-answer')"
          >
            <span>Проверить ответ</span>
            <span>⚜</span>
          </button>

          <!-- 2. Incorrect Answer: User is BLOCKED from proceeding, MUST retry and fix! -->
          <button
            v-else-if="!checkResult.is_correct"
            type="button"
            class="btn-footer-action btn-retry"
            @click="$emit('retry-current')"
          >
            <span>Исправить ответ ↺</span>
          </button>

          <!-- 3. Correct Answer: Allowed to advance to next question -->
          <button
            v-else
            type="button"
            class="btn-footer-action btn-next"
            @click="$emit('next-question')"
          >
            <span>{{ currentIndex < total - 1 ? 'Дальше ➔' : 'Завершить урок 🏆' }}</span>
          </button>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'

const props = defineProps({
  question: { type: Object, default: null },
  checkResult: { type: Object, default: null },
  currentIndex: { type: Number, default: 0 },
  total: { type: Number, default: 1 },
  lives: { type: Number, default: 5 },
  heartShaking: { type: Boolean, default: false },
  lostHeartIndex: { type: Number, default: -1 },
  finished: { type: Boolean, default: false },
  baseXp: { type: Number, default: 50 },
  penaltyXp: { type: Number, default: 0 },
  earnedXp: { type: Number, default: 50 },
  streakDays: { type: Number, default: 0 },
  newAchievements: { type: Array, default: () => [] },
  selectedAnswer: { type: String, default: '' },
  canCheck: { type: Boolean, default: false },
  // Builder
  builderTokens: { type: Array, default: () => [] },
  availableTokens: { type: Array, default: () => [] },
  // Match
  matchLeftKeys: { type: Array, default: () => [] },
  matchRightValues: { type: Array, default: () => [] },
  selectedMatchKey: { type: [String, null], default: null },
  selectedMatchVal: { type: [String, null], default: null },
  matchedPairs: { type: Object, default: () => new Set() },
  matchedValuesSet: { type: Object, default: () => new Set() },
  matchShakeKey: { type: [String, null], default: null },
  matchShakeVal: { type: [String, null], default: null }
})

const emit = defineEmits([
  'exit', 'submit-answer', 'retry-current', 'next-question', 'finish',
  'select-choice', 'add-token', 'remove-token',
  'select-match-left', 'select-match-right', 'speak'
])

const progressPercent = computed(() => {
  if (!props.total) return 0
  return Math.round(((props.currentIndex + 1) / props.total) * 100)
})

const feedbackClass = computed(() => {
  if (!props.checkResult) return ''
  return props.checkResult.is_correct ? 'feedback-correct' : 'feedback-wrong'
})

const parsedOptions = computed(() => {
  if (!props.question?.options) return []
  const opts = props.question.options
  if (Array.isArray(opts)) return opts
  if (typeof opts === 'string') {
    try { return JSON.parse(opts) } catch { return [opts] }
  }
  return []
})

const formatType = (t) => {
  if (t === 'spelling' || t === 'writing') return '✍ Письменный ввод (Writing)'
  if (t === 'dialogue') return '💬 Диалог с персонажем Таверны (Dialogue)'
  if (t === 'builder') return '🧩 Сборка сложного предложения'
  if (t === 'match') return '🔗 Соедини пары линиями (Match)'
  if (t === 'choice') return '🎯 Выбор верного ответа'
  if (t === 'listening') return '🎧 Аудирование'
  return '📝 Задание'
}

// ══════════════════════════════════════════════════════════════════
// SVG LINE DRAWING MECHANIC FOR WORD MATCH
// ══════════════════════════════════════════════════════════════════
const matchBoardRef = ref(null)
const leftItemRefs = {}
const rightItemRefs = {}

function setLeftItemRef(key, el) { if (el) leftItemRefs[key] = el }
function setRightItemRef(val, el) { if (el) rightItemRefs[val] = el }

const isDragging = ref(false)
const draggingKey = ref(null)
const dragStart = ref(null)
const dragCurrent = ref({ x: 0, y: 0 })
const drawnLines = ref([])
const flashErrorLine = ref(null)

function startDragLeft(key, e) {
  if (props.matchedPairs.has(key) || (props.checkResult && props.checkResult.is_correct)) return
  const el = leftItemRefs[key]
  if (!el || !matchBoardRef.value) return
  const bRect = matchBoardRef.value.getBoundingClientRect()
  const elRect = el.getBoundingClientRect()

  const startX = elRect.right - bRect.left
  const startY = elRect.top + elRect.height / 2 - bRect.top

  isDragging.value = true
  draggingKey.value = key
  dragStart.value = { x: startX, y: startY }
  dragCurrent.value = { x: startX, y: startY }

  window.addEventListener('mousemove', onGlobalMouseMove)
  window.addEventListener('mouseup', onGlobalMouseUp)
}

function startTouchLeft(key, e) {
  if (props.matchedPairs.has(key) || (props.checkResult && props.checkResult.is_correct)) return
  const el = leftItemRefs[key]
  if (!el || !matchBoardRef.value) return
  const bRect = matchBoardRef.value.getBoundingClientRect()
  const elRect = el.getBoundingClientRect()

  const startX = elRect.right - bRect.left
  const startY = elRect.top + elRect.height / 2 - bRect.top

  isDragging.value = true
  draggingKey.value = key
  dragStart.value = { x: startX, y: startY }
  dragCurrent.value = { x: startX, y: startY }

  window.addEventListener('touchmove', onGlobalTouchMove)
  window.addEventListener('touchend', onGlobalTouchEnd)
}

function onGlobalMouseMove(e) {
  if (!isDragging.value || !matchBoardRef.value) return
  const bRect = matchBoardRef.value.getBoundingClientRect()
  dragCurrent.value = {
    x: e.clientX - bRect.left,
    y: e.clientY - bRect.top
  }
}

function onGlobalTouchMove(e) {
  if (!isDragging.value || !matchBoardRef.value) return
  const touch = e.touches[0]
  if (!touch) return
  const bRect = matchBoardRef.value.getBoundingClientRect()
  dragCurrent.value = {
    x: touch.clientX - bRect.left,
    y: touch.clientY - bRect.top
  }
}

function onGlobalMouseUp(e) {
  window.removeEventListener('mousemove', onGlobalMouseMove)
  window.removeEventListener('mouseup', onGlobalMouseUp)
  if (!isDragging.value) return

  // Check element under cursor
  const targetEl = document.elementFromPoint(e.clientX, e.clientY)
  checkDropTarget(targetEl)
  isDragging.value = false
  dragStart.value = null
  draggingKey.value = null
}

function onGlobalTouchEnd(e) {
  window.removeEventListener('touchmove', onGlobalTouchMove)
  window.removeEventListener('touchend', onGlobalTouchEnd)
  if (!isDragging.value) return

  const touch = e.changedTouches[0]
  if (touch) {
    const targetEl = document.elementFromPoint(touch.clientX, touch.clientY)
    checkDropTarget(targetEl)
  }
  isDragging.value = false
  dragStart.value = null
  draggingKey.value = null
}

function checkDropTarget(targetEl) {
  if (!targetEl || !draggingKey.value) return
  const pill = targetEl.closest('.right-col .match-pill-card')
  if (!pill) return

  // Find matching right value
  const val = Object.keys(rightItemRefs).find(k => rightItemRefs[k] === pill)
  if (val) {
    handleConnectAttempt(draggingKey.value, val)
  }
}

function endDragRight(val, e) {
  if (isDragging.value && draggingKey.value) {
    handleConnectAttempt(draggingKey.value, val)
  }
}

function clickSelectLeft(key) {
  if (props.matchedPairs.has(key)) return
  emit('select-match-left', key)
}

function clickSelectRight(val) {
  if (props.matchedValuesSet.has(val)) return
  emit('select-match-right', val)
  if (props.selectedMatchKey) {
    handleConnectAttempt(props.selectedMatchKey, val)
  }
}

function handleConnectAttempt(key, val) {
  let opts = props.question?.options
  if (typeof opts === 'string') { try { opts = JSON.parse(opts) } catch { opts = {} } }

  const isCorrect = opts[key] === val
  const el1 = leftItemRefs[key]
  const el2 = rightItemRefs[val]
  if (!el1 || !el2 || !matchBoardRef.value) return

  const bRect = matchBoardRef.value.getBoundingClientRect()
  const r1 = el1.getBoundingClientRect()
  const r2 = el2.getBoundingClientRect()

  const x1 = r1.right - bRect.left
  const y1 = r1.top + r1.height / 2 - bRect.top
  const x2 = r2.left - bRect.left
  const y2 = r2.top + r2.height / 2 - bRect.top

  if (isCorrect) {
    // Add permanent completed line
    drawnLines.value.push({ key, val, x1, y1, x2, y2 })
  } else {
    // Flash red failing line
    flashErrorLine.value = { x1, y1, x2, y2 }
    setTimeout(() => { flashErrorLine.value = null }, 600)
  }
}

// Watch question changes to reset match lines
watch(() => props.question, () => {
  drawnLines.value = []
  flashErrorLine.value = null
  isDragging.value = false
}, { immediate: true })

onUnmounted(() => {
  window.removeEventListener('mousemove', onGlobalMouseMove)
  window.removeEventListener('mouseup', onGlobalMouseUp)
  window.removeEventListener('touchmove', onGlobalTouchMove)
  window.removeEventListener('touchend', onGlobalTouchEnd)
})
</script>

<style scoped>
/* ═══ ROOT LESSON RUNNER (DARK WOOD & TAVERN AMBIENCE) ═══ */
.lesson-runner {
  position: absolute;
  inset: 0;
  width: 100vw;
  height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background:
    radial-gradient(ellipse at 50% 25%, #221207 0%, #120904 60%, #070301 100%);
  overflow: hidden;
  user-select: none;
  z-index: 40;
  color: #fef3c7;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* ═══ HUD BAR ═══ */
.hud-bar {
  max-width: 960px;
  margin: 0 auto;
  width: 100%;
  padding: 16px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.hud-close-btn {
  background: #1c120c;
  border: 1px solid #8b5a2b;
  border-radius: 10px;
  color: #fde68a;
  width: 38px;
  height: 38px;
  font-size: 16px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  box-shadow: 0 4px 12px rgba(0,0,0,0.7);
}
.hud-close-btn:hover {
  border-color: #ef4444;
  color: #ef4444;
  background: rgba(239, 68, 68, 0.15);
  transform: scale(1.05);
}

.hud-progress-wrap {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 14px;
}

.hud-progress-bar {
  flex: 1;
  height: 10px;
  background: #0d0703;
  border: 1px solid #5a2e0c;
  border-radius: 999px;
  overflow: hidden;
  box-shadow: inset 0 2px 4px rgba(0,0,0,0.8);
}

.hud-progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #d97706 0%, #f59e0b 60%, #fef08a 100%);
  border-radius: 999px;
  transition: width 0.35s ease;
  box-shadow: 0 0 10px rgba(245, 158, 11, 0.6);
}

.hud-progress-text {
  font-family: 'Cinzel', serif;
  font-size: 13px;
  font-weight: 800;
  color: #fde68a;
  min-width: 55px;
}

.hud-lives {
  display: flex;
  gap: 4px;
}
.hud-heart {
  font-size: 20px;
  filter: drop-shadow(0 0 6px rgba(239, 68, 68, 0.8));
  transition: transform 0.2s, filter 0.2s;
}
.hud-heart.heart-empty {
  filter: grayscale(1) opacity(0.2);
}

/* ═══ EXERCISE WORKSPACE CONTAINER ═══ */
.exercise-container {
  max-width: 860px;
  margin: 0 auto;
  width: 100%;
  padding: 10px 24px 30px;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.exercise-type-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  align-self: flex-start;
  font-family: 'Cinzel', serif;
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 1px;
  color: #f59e0b;
  background: #1c120c;
  border: 1px solid #8b5a2b;
  border-radius: 8px;
  padding: 4px 12px;
  margin-bottom: 12px;
}
.tag-rune { font-size: 12px; color: #d4af37; }

.exercise-prompt {
  font-family: 'Cinzel', serif;
  font-size: clamp(20px, 3.2vw, 26px);
  font-weight: 900;
  color: #fef3c7;
  line-height: 1.35;
  margin-bottom: 24px;
  text-shadow: 0 2px 6px rgba(0,0,0,0.8);
}

/* ── SPELLING & WRITING (MANUAL KEYBOARD INPUT) ── */
.spelling-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.spelling-card-box {
  background: linear-gradient(180deg, #261609 0%, #150b04 100%);
  border: 1.5px solid #8b5a2b;
  border-radius: 16px;
  padding: 22px 26px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 8px 24px rgba(0,0,0,0.7), inset 0 1px 1px rgba(212, 175, 55, 0.2);
}

.spelling-word-ru {
  font-size: 22px;
  font-weight: 800;
  color: #fef08a;
  letter-spacing: 0.5px;
}

.btn-audio {
  background: #1c120c;
  border: 1px solid #8b5a2b;
  border-radius: 10px;
  padding: 8px 16px;
  font-size: 12px;
  font-weight: 800;
  color: #fde68a;
  cursor: pointer;
  transition: all 0.2s;
}
.btn-audio:hover {
  border-color: #d4af37;
  color: #fff;
  transform: translateY(-1px);
  box-shadow: 0 0 14px rgba(212, 175, 55, 0.35);
}

.spelling-input-row {
  width: 100%;
}

.spelling-input-field {
  width: 100%;
  padding: 16px 20px;
  background: #150b05;
  border: 2px solid #8b5a2b;
  border-radius: 14px;
  color: #fef3c7;
  font-size: 18px;
  font-weight: 700;
  outline: none;
  transition: all 0.2s;
  box-shadow: inset 0 2px 6px rgba(0,0,0,0.8);
}
.spelling-input-field:focus {
  border-color: #d4af37;
  box-shadow: 0 0 18px rgba(212, 175, 55, 0.4), inset 0 2px 6px rgba(0,0,0,0.8);
}

.exercise-hint-box {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #d6d3d1;
  background: rgba(40, 22, 10, 0.6);
  border-radius: 8px;
  padding: 8px 14px;
  border-left: 3px solid #f59e0b;
}

/* ── DIALOGUE WITH TAVERN NPC ── */
.dialogue-container {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.npc-dialogue-plate {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  background: linear-gradient(180deg, #261609 0%, #150b04 100%);
  border: 1.5px solid #8b5a2b;
  border-radius: 18px;
  padding: 16px 20px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.7), inset 0 1px 1px rgba(212, 175, 55, 0.2);
}

.npc-avatar-gem {
  width: 60px;
  height: 60px;
  flex-shrink: 0;
  background: radial-gradient(circle, #78350f 0%, #1c120c 100%);
  border: 2px solid #d4af37;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  box-shadow: 0 0 14px rgba(212, 175, 55, 0.35);
}

.npc-speech-bubble {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.npc-header-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.npc-name {
  font-family: 'Cinzel', serif;
  font-size: 13px;
  font-weight: 900;
  color: #f59e0b;
  letter-spacing: 0.5px;
}

.btn-npc-audio {
  background: #1c120c;
  border: 1px solid #8b5a2b;
  border-radius: 8px;
  padding: 4px 10px;
  font-size: 11px;
  font-weight: 800;
  color: #fde68a;
  cursor: pointer;
  transition: all 0.2s;
}
.btn-npc-audio:hover {
  border-color: #d4af37;
  color: #fff;
}

.npc-speech-text {
  font-size: 18px;
  font-weight: 700;
  color: #fef08a;
  line-height: 1.4;
  font-style: italic;
}

.dialogue-choices-grid {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.dialogue-choice-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  background: #1c120c;
  border: 1.5px solid #8b5a2b;
  border-radius: 14px;
  color: #fef3c7;
  cursor: pointer;
  transition: all 0.2s;
  text-align: left;
}
.dialogue-choice-card:hover:not(:disabled) {
  border-color: #d4af37;
  background: #2a1a10;
  transform: translateX(4px);
  box-shadow: 0 4px 16px rgba(0,0,0,0.7), 0 0 14px rgba(212, 175, 55, 0.25);
}
.dialogue-choice-card.selected {
  border-color: #d4af37;
  background: linear-gradient(90deg, rgba(212, 175, 55, 0.25) 0%, rgba(139, 90, 43, 0.35) 100%);
  box-shadow: 0 0 18px rgba(212, 175, 55, 0.4);
}

.dialogue-reply-text {
  font-size: 15px;
  font-weight: 700;
}

.dialogue-input-field {
  width: 100%;
  padding: 16px 20px;
  background: #150b05;
  border: 2px solid #8b5a2b;
  border-radius: 14px;
  color: #fef3c7;
  font-size: 17px;
  font-weight: 700;
  outline: none;
  transition: all 0.2s;
}
.dialogue-input-field:focus {
  border-color: #d4af37;
  box-shadow: 0 0 18px rgba(212, 175, 55, 0.4);
}

/* ── SENTENCE BUILDER ── */
.builder-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.builder-dropzone {
  min-height: 80px;
  background: rgba(20, 11, 5, 0.85);
  border: 2px dashed #8b5a2b;
  border-radius: 16px;
  padding: 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}
.builder-hint {
  font-size: 14px;
  color: #a8a29e;
  font-style: italic;
}

.builder-bank {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
}

.token-chip {
  padding: 10px 18px;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 800;
  cursor: pointer;
  transition: all 0.2s;
}
.selected-token {
  background: linear-gradient(180deg, #78350f 0%, #451a03 100%);
  border: 1.5px solid #d4af37;
  color: #fef08a;
  box-shadow: 0 2px 8px rgba(0,0,0,0.6);
}
.bank-token {
  background: #1c120c;
  border: 1.5px solid #8b5a2b;
  color: #fef3c7;
  box-shadow: 0 3px 10px rgba(0,0,0,0.7);
}
.bank-token:hover:not(:disabled) {
  border-color: #d4af37;
  background: #2a1a10;
  transform: translateY(-2px);
  box-shadow: 0 0 12px rgba(212, 175, 55, 0.35);
}

/* ── WORD MATCH (INTERACTIVE SVG LINES) ── */
.match-interactive-board {
  position: relative;
  width: 100%;
  padding: 10px 0;
}

.match-svg-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 10;
}

.svg-line-dragging {
  stroke: #d4af37;
  stroke-width: 3.5px;
  stroke-dasharray: 6 3;
  filter: url(#gold-line-glow);
  animation: svg-dash-flow 0.5s linear infinite;
}

@keyframes svg-dash-flow {
  from { stroke-dashoffset: 0; }
  to { stroke-dashoffset: 9; }
}

.svg-line-completed {
  stroke: #10b981;
  stroke-width: 4px;
  filter: url(#emerald-glow);
}

.svg-line-error {
  stroke: #ef4444;
  stroke-width: 4px;
  filter: drop-shadow(0 0 10px #ef4444);
}

.match-instructions {
  font-size: 13px;
  color: #f59e0b;
  font-weight: 700;
  text-align: center;
  margin-bottom: 16px;
}

.match-columns-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 70px;
  position: relative;
  z-index: 5;
}

.match-col {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.match-pill-card {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 18px;
  background: #1c120c;
  border: 1.5px solid #8b5a2b;
  border-radius: 12px;
  color: #fef3c7;
  font-size: 14.5px;
  font-weight: 800;
  cursor: grab;
  transition: all 0.2s;
  box-shadow: 0 4px 12px rgba(0,0,0,0.6);
}
.match-pill-card:hover {
  border-color: #d4af37;
  background: #2a1a10;
  box-shadow: 0 0 14px rgba(212, 175, 55, 0.35);
}
.match-pill-card.is-active {
  border-color: #d4af37;
  background: #3a2211;
  box-shadow: 0 0 18px rgba(212, 175, 55, 0.5);
}
.match-pill-card.is-matched {
  border-color: #10b981;
  background: rgba(16, 185, 129, 0.15);
  color: #a7f3d0;
  cursor: default;
}
.match-connector-pin {
  font-size: 11px;
  color: #d4af37;
}

/* ── MULTIPLE CHOICE ── */
.choice-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.choice-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}
.choice-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 18px;
  background: #1c120c;
  border: 1.5px solid #8b5a2b;
  border-radius: 14px;
  color: #fef3c7;
  font-size: 15px;
  font-weight: 800;
  cursor: pointer;
  transition: all 0.2s;
  text-align: left;
}
.choice-card:hover:not(:disabled) {
  border-color: #d4af37;
  background: #2a1a10;
  transform: translateY(-2px);
  box-shadow: 0 0 16px rgba(212, 175, 55, 0.3);
}
.choice-card.selected {
  border-color: #d4af37;
  background: linear-gradient(90deg, rgba(212, 175, 55, 0.25) 0%, rgba(139, 90, 43, 0.35) 100%);
  box-shadow: 0 0 18px rgba(212, 175, 55, 0.45);
}
.choice-num {
  width: 28px;
  height: 28px;
  background: #3a2312;
  border: 1px solid #8b5a2b;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Cinzel', serif;
  font-size: 12px;
  color: #f3d299;
}

/* ═══ SUMMARY CARD (XP BREAKDOWN) ═══ */
.summary-container {
  max-width: 620px;
  margin: auto;
  width: 100%;
  padding: 20px;
}

.summary-card {
  background: linear-gradient(180deg, #221207 0%, #120904 100%);
  border: 2px solid #8b5a2b;
  border-radius: 20px;
  padding: 28px 24px;
  text-align: center;
  box-shadow: 0 20px 50px rgba(0,0,0,0.9), 0 0 25px rgba(212, 175, 55, 0.2);
}

.summary-trophy { font-size: 52px; margin-bottom: 8px; }
.summary-title {
  font-family: 'Cinzel', serif;
  font-size: 24px;
  font-weight: 900;
  color: #fef08a;
  margin-bottom: 4px;
}
.summary-sub {
  font-size: 13px;
  color: #d6d3d1;
  margin-bottom: 20px;
}

.summary-xp-breakdown {
  background: #150b05;
  border: 1.5px solid #8b5a2b;
  border-radius: 14px;
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 20px;
  text-align: left;
}
.breakdown-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  font-weight: 700;
}
.breakdown-label { color: #d6d3d1; }
.breakdown-val.base-val { color: #f59e0b; font-weight: 900; }
.breakdown-val.penalty-val { color: #ef4444; font-weight: 900; }
.breakdown-divider {
  height: 1px;
  background: #5a2e0c;
  margin: 4px 0;
}
.breakdown-row.total-row {
  font-family: 'Cinzel', serif;
  font-size: 15px;
  font-weight: 900;
}
.total-val {
  color: #fef08a;
  font-size: 18px;
  text-shadow: 0 0 8px rgba(245, 158, 11, 0.6);
}

.summary-stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 20px;
}
.sum-box {
  background: #1c120c;
  border: 1px solid #8b5a2b;
  border-radius: 12px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}
.sum-icon { font-size: 20px; }
.sum-val {
  font-family: 'Cinzel', serif;
  font-size: 14px;
  font-weight: 900;
  color: #fef3c7;
}
.sum-lbl { font-size: 10px; color: #a8a29e; }

.btn-summary-continue {
  width: 100%;
  padding: 14px;
  background: linear-gradient(180deg, #8b5a2b 0%, #5a2e0c 100%);
  border: 1.5px solid #d4af37;
  border-radius: 14px;
  color: #fef08a;
  font-family: 'Cinzel', serif;
  font-size: 14px;
  font-weight: 900;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  transition: all 0.2s;
  box-shadow: 0 6px 18px rgba(0,0,0,0.8);
}
.btn-summary-continue:hover {
  transform: translateY(-2px);
  border-color: #fef08a;
  box-shadow: 0 8px 24px rgba(212, 175, 55, 0.4);
}

/* ═══ BOTTOM FOOTER HUD ═══ */
.bottom-hud-footer {
  width: 100%;
  background: #160c06;
  border-top: 2px solid #5a2e0c;
  padding: 18px 24px;
  box-shadow: 0 -10px 30px rgba(0,0,0,0.85);
  transition: background 0.3s;
}
.bottom-hud-footer.feedback-correct {
  background: linear-gradient(180deg, #132213 0%, #0d160d 100%);
  border-top-color: #10b981;
}
.bottom-hud-footer.feedback-wrong {
  background: linear-gradient(180deg, #28100f 0%, #170808 100%);
  border-top-color: #ef4444;
}

.bottom-footer-container {
  max-width: 960px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.feedback-info {
  display: flex;
  align-items: center;
  gap: 14px;
}
.feedback-icon { font-size: 30px; }
.feedback-texts { display: flex; flex-direction: column; gap: 2px; }
.feedback-title {
  font-family: 'Cinzel', serif;
  font-size: 16px;
  font-weight: 900;
  color: #fef3c7;
}
.feedback-detail { font-size: 13px; color: #d6d3d1; }
.feedback-placeholder { font-size: 14px; color: #a8a29e; font-style: italic; }

.btn-footer-action {
  padding: 12px 28px;
  border-radius: 12px;
  font-family: 'Cinzel', serif;
  font-size: 14px;
  font-weight: 900;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
}
.btn-footer-action:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-check {
  background: linear-gradient(180deg, #8b5a2b 0%, #5a2e0c 100%);
  border: 1.5px solid #d4af37;
  color: #fef08a;
  box-shadow: 0 4px 14px rgba(0,0,0,0.7);
}
.btn-check:hover:not(:disabled) {
  border-color: #fef08a;
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(212, 175, 55, 0.35);
}

.btn-retry {
  background: linear-gradient(180deg, #991b1b 0%, #581111 100%);
  border: 1.5px solid #ef4444;
  color: #fff;
  box-shadow: 0 4px 14px rgba(239, 68, 68, 0.4);
}
.btn-retry:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(239, 68, 68, 0.6);
}

.btn-next {
  background: linear-gradient(180deg, #059669 0%, #064e3b 100%);
  border: 1.5px solid #10b981;
  color: #fff;
  box-shadow: 0 4px 14px rgba(16, 185, 129, 0.4);
}
.btn-next:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(16, 185, 129, 0.6);
}
</style>
