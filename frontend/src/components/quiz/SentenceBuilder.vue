<template>
  <div class="builder-root relative" :class="rootStatusClass">
    <!-- Заголовок строки фразы -->
    <div class="mb-2 flex items-end justify-between gap-3 px-1">
      <div class="min-w-0">
        <p class="font-['Cinzel',serif] text-[9px] font-black uppercase tracking-[0.22em] text-amber-400/75 sm:text-[10px]">
          Строка фразы
        </p>
        <p class="mt-0.5 text-[10px] text-amber-200/35">
          Нажимайте на слова или перетаскивайте их
        </p>
      </div>
      <button
        v-if="phrase.length"
        type="button"
        class="shrink-0 rounded-lg border border-amber-700/40 bg-amber-950/50 px-2.5 py-1 text-[10px] font-bold text-amber-300/80 transition hover:border-amber-400/60 hover:text-amber-200 active:scale-95 disabled:opacity-40"
        :disabled="disabled"
        @click="clearPhrase"
      >
        Очистить
      </button>
    </div>

    <!-- Зона сборки предложения -->
    <div
      ref="phraseEl"
      class="phrase-line relative flex min-h-[92px] w-full flex-wrap content-start items-center gap-2 rounded-2xl border-2 border-dashed px-3 py-3 transition-all duration-200 sm:min-h-[104px] sm:px-4"
      :class="phraseLineClass"
    >
      <!-- Подсказка для пустой строки -->
      <div v-if="!phrase.length" class="pointer-events-none flex w-full flex-col items-center justify-center gap-1.5 py-2 text-center">
        <span class="text-xl opacity-45">🪶</span>
        <span class="max-w-[280px] text-[11px] font-medium leading-relaxed text-amber-200/35 sm:text-xs">
          Коснитесь слов в банке ниже, чтобы собрать фразу
        </span>
      </div>

      <TransitionGroup name="token-pop" tag="div" class="flex min-w-0 max-w-full flex-wrap items-center gap-2">
        <button
          v-for="(token, idx) in phrase"
          :key="token.id"
          :ref="(el) => setPhraseTokenRef(token.id, el)"
          type="button"
          class="token-chip phrase-token group relative touch-none select-none break-words rounded-xl border px-3 py-2 text-[13px] font-bold leading-tight [overflow-wrap:anywhere] transition-all duration-150 disabled:cursor-default sm:text-sm"
          :class="[
            phraseTokenClass,
            isDropBefore(idx) ? 'drop-before' : '',
            dragging && dragging.token.id === token.id ? 'token-in-drag' : ''
          ]"
          :disabled="disabled"
          :aria-label="`Убрать слово ${token.word}`"
          @click="onTokenClick(token, 'phrase')"
          @pointerdown="onPointerDown($event, token, 'phrase')"
          @contextmenu.prevent
        >
          <span>{{ token.word }}</span>
          <span class="ml-1.5 text-[9px] font-black text-amber-300/45 transition group-hover:text-red-300" aria-hidden="true">✕</span>
        </button>
      </TransitionGroup>

      <!-- Индикатор вставки в конец фразы -->
      <span v-if="isDropAtEnd" class="drop-line" aria-hidden="true"></span>
    </div>

    <!-- Разделитель -->
    <div class="my-3 flex items-center gap-3">
      <span class="h-px flex-1 bg-gradient-to-r from-transparent via-amber-700/45 to-amber-700/20"></span>
      <span class="flex items-center gap-1.5 rounded-full border border-amber-800/40 bg-black/25 px-2.5 py-1 text-[9px] font-black uppercase tracking-[0.18em] text-amber-300/60">
        <span class="text-[8px]">⚜</span>
        Банк слов
        <span class="tabular-nums text-amber-200/45">{{ bank.length }}</span>
      </span>
      <span class="h-px flex-1 bg-gradient-to-l from-transparent via-amber-700/45 to-amber-700/20"></span>
    </div>

    <!-- Банк доступных токенов -->
    <div
      ref="bankEl"
      class="word-bank relative flex min-h-[76px] w-full flex-wrap items-center justify-center gap-2 rounded-2xl border border-amber-900/40 bg-black/20 px-3 py-3 transition-all duration-200 sm:min-h-[86px]"
      :class="{ 'bank-hover': hoverTarget === 'bank' && dragging }"
    >
      <TransitionGroup name="token-pop" tag="div" class="flex min-w-0 max-w-full flex-wrap items-center justify-center gap-2">
        <button
          v-for="token in bank"
          :key="token.id"
          type="button"
          class="token-chip bank-token group relative touch-none select-none break-words rounded-xl border px-3 py-2 text-[13px] font-bold leading-tight [overflow-wrap:anywhere] transition-all duration-150 active:scale-95 disabled:cursor-default sm:text-sm"
          :class="[
            bankTokenClass,
            dragging && dragging.token.id === token.id ? 'token-in-drag' : ''
          ]"
          :disabled="disabled"
          :aria-label="`Добавить слово ${token.word}`"
          @click="onTokenClick(token, 'bank')"
          @pointerdown="onPointerDown($event, token, 'bank')"
          @contextmenu.prevent
        >
          <span>{{ token.word }}</span>
          <span class="ml-1.5 text-[10px] font-black text-amber-500/0 transition group-hover:text-amber-300/80" aria-hidden="true">+</span>
        </button>
      </TransitionGroup>

      <p v-if="!bank.length" class="pointer-events-none flex items-center gap-2 text-[11px] font-medium text-emerald-300/45">
        <span>✓</span>
        Все слова использованы — проверьте порядок
      </p>
    </div>

    <p class="mt-3 flex items-center justify-center gap-1.5 text-center text-[10px] leading-relaxed text-amber-200/30">
      <span>💡</span>
      <span>Длинные слова и фразы переносятся автоматически, поэтому карточка не «ломает» экран.</span>
    </p>

    <!-- Озвучивание состояния фразы для скринридеров (touch + клавиатура) -->
    <p class="sr-only" role="status" aria-live="polite">{{ phraseAnnouncement }}</p>

    <!-- Летящий призрак токена при drag&drop -->
    <Teleport to="body">
      <div
        v-if="ghost.visible"
        class="drag-ghost"
        :style="{ transform: `translate3d(${ghost.x}px, ${ghost.y}px, 0) translate(-50%, -50%)` }"
        aria-hidden="true"
      >
        {{ ghost.word }}
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { computed, ref, reactive, watch, onUnmounted } from 'vue'

const props = defineProps({
  options: { type: Array, default: () => [] },
  modelValue: { type: Array, default: () => [] },
  disabled: { type: Boolean, default: false },
  status: { type: String, default: '' },
  resetKey: { type: [String, Number], default: 0 }
})

const emit = defineEmits(['update:modelValue'])

const phraseEl = ref(null)
const bankEl = ref(null)
const bank = ref([])
const phrase = ref([])
const dragging = ref(null)
const hoverTarget = ref('')
const hoverGap = ref(null)
const activeId = ref(null)
const suppressClick = ref(false)
const ghost = reactive({ visible: false, x: 0, y: 0, word: '' })

const phraseTokenEls = new Map()
let nextUid = 0
let dragCandidate = null
let suppressTimer = null

const optionsKey = computed(() => (props.options || []).map((option) => String(option)).join('\u0001'))

const rootStatusClass = computed(() => {
  if (props.status === 'correct') return 'builder-correct'
  if (props.status === 'wrong') return 'builder-wrong'
  return ''
})

const phraseLineClass = computed(() => {
  if (props.status === 'correct') {
    return 'border-emerald-400/80 bg-[linear-gradient(180deg,rgba(6,78,59,.28),rgba(3,32,25,.48))] shadow-[0_0_0_1px_rgba(52,211,153,.18),0_0_28px_-6px_rgba(16,185,129,.35),inset_0_2px_14px_rgba(0,0,0,.5)]'
  }
  if (props.status === 'wrong') {
    return 'border-red-500/75 bg-[linear-gradient(180deg,rgba(127,29,29,.2),rgba(53,10,10,.42))] shadow-[0_0_0_1px_rgba(248,113,113,.16),0_0_26px_-8px_rgba(239,68,68,.35),inset_0_2px_14px_rgba(0,0,0,.5)]'
  }
  if (hoverTarget.value === 'phrase' && dragging.value) {
    return 'border-amber-300/90 bg-[linear-gradient(180deg,rgba(120,53,15,.32),rgba(41,20,8,.48))] shadow-[0_0_0_1px_rgba(251,191,36,.2),0_0_30px_-6px_rgba(245,158,11,.35),inset_0_2px_14px_rgba(0,0,0,.5)]'
  }
  return 'border-amber-700/55 bg-[linear-gradient(180deg,rgba(28,17,9,.72),rgba(10,6,3,.82))] shadow-[inset_0_2px_14px_rgba(0,0,0,.55),0_1px_0_rgba(255,255,255,.03)]'
})

const phraseTokenClass = computed(() => {
  if (props.status === 'correct') {
    return 'border-emerald-300/70 bg-[linear-gradient(180deg,rgba(6,95,70,.95),rgba(4,55,43,.98))] text-emerald-50 shadow-[0_4px_12px_rgba(0,0,0,.55),0_0_12px_rgba(16,185,129,.18),inset_0_1px_0_rgba(255,255,255,.12)]'
  }
  if (props.status === 'wrong') {
    return 'border-red-300/60 bg-[linear-gradient(180deg,rgba(153,27,27,.9),rgba(80,12,12,.98))] text-red-50 shadow-[0_4px_12px_rgba(0,0,0,.55),inset_0_1px_0_rgba(255,255,255,.1)]'
  }
  return 'border-amber-300/55 bg-[linear-gradient(180deg,rgba(146,64,14,.88),rgba(88,34,8,.96))] text-amber-50 shadow-[0_4px_12px_rgba(0,0,0,.55),inset_0_1px_0_rgba(255,255,255,.14)] hover:-translate-y-0.5 hover:border-amber-200/80 hover:shadow-[0_8px_18px_-6px_rgba(245,158,11,.35),inset_0_1px_0_rgba(255,255,255,.18)]'
})

const bankTokenClass = computed(() => {
  return 'border-amber-800/65 bg-[linear-gradient(180deg,rgba(44,27,15,.95),rgba(23,13,7,.98))] text-amber-50/90 shadow-[0_4px_12px_rgba(0,0,0,.6),inset_0_1px_0_rgba(255,255,255,.07)] hover:-translate-y-1 hover:border-amber-400/75 hover:text-amber-50 hover:shadow-[0_10px_20px_-8px_rgba(245,158,11,.42),inset_0_1px_0_rgba(255,255,255,.1)]'
})

const isDropAtEnd = computed(() => {
  return Boolean(dragging.value) && hoverTarget.value === 'phrase' && hoverGap.value === phrase.value.length
})

const phraseAnnouncement = computed(() => {
  if (!phrase.value.length) return 'Строка фразы пуста'
  return `Собрано слов: ${phrase.value.length}. Фраза: ${phrase.value.map((token) => token.word).join(' ')}`
})

watch(
  [() => props.resetKey, optionsKey],
  () => resetBuilder(),
  { immediate: true }
)

function vibrate(duration = 8) {
  try {
    if (typeof navigator !== 'undefined' && navigator.vibrate) navigator.vibrate(duration)
  } catch (e) {
    /* haptics are optional */
  }
}

function clamp(value, min, max) {
  return Math.min(Math.max(value, min), max)
}

function makeToken(word, originalIndex) {
  return {
    id: `token-${nextUid++}`,
    word: String(word),
    originalIndex
  }
}

function resetBuilder() {
  phrase.value = []
  bank.value = (props.options || []).map((word, index) => makeToken(word, index))
  phraseTokenEls.clear()
  dragging.value = null
  hoverTarget.value = ''
  hoverGap.value = null
  activeId.value = null
  ghost.visible = false
  emitModel()
}

function emitModel() {
  emit('update:modelValue', phrase.value.map((token) => token.word))
}

function setPhraseTokenRef(id, el) {
  if (el) phraseTokenEls.set(id, el)
  else phraseTokenEls.delete(id)
}

function addToken(token, index = phrase.value.length) {
  if (props.disabled) return
  const bankIndex = bank.value.findIndex((item) => item.id === token.id)
  if (bankIndex === -1) return

  bank.value.splice(bankIndex, 1)
  const insertAt = Math.max(0, Math.min(index, phrase.value.length))
  phrase.value.splice(insertAt, 0, token)
  emitModel()
  vibrate(10)
}

function removeToken(token) {
  if (props.disabled) return
  const phraseIndex = phrase.value.findIndex((item) => item.id === token.id)
  if (phraseIndex === -1) return

  phrase.value.splice(phraseIndex, 1)
  bank.value.push(token)
  bank.value.sort((a, b) => a.originalIndex - b.originalIndex)
  emitModel()
  vibrate(10)
}

function moveWithinPhrase(token, gapIndex) {
  if (props.disabled) return
  const from = phrase.value.findIndex((item) => item.id === token.id)
  if (from === -1) return

  phrase.value.splice(from, 1)
  let target = gapIndex
  if (from < gapIndex) target -= 1
  target = Math.max(0, Math.min(target, phrase.value.length))
  phrase.value.splice(target, 0, token)
  emitModel()
  vibrate(8)
}

function clearPhrase() {
  if (props.disabled || !phrase.value.length) return
  bank.value.push(...phrase.value)
  bank.value.sort((a, b) => a.originalIndex - b.originalIndex)
  phrase.value = []
  emitModel()
  vibrate(12)
}

function onTokenClick(token, source) {
  if (suppressClick.value) {
    suppressClick.value = false
    return
  }
  if (source === 'bank') addToken(token)
  else removeToken(token)
}

function onPointerDown(event, token, source) {
  if (props.disabled) return
  if (event.pointerType === 'mouse' && event.button !== 0) return

  activeId.value = token.id
  dragCandidate = {
    token,
    source,
    startX: event.clientX,
    startY: event.clientY,
    pointerId: event.pointerId,
    moved: false
  }

  window.addEventListener('pointermove', onPointerMove, { passive: false })
  window.addEventListener('pointerup', onPointerUp)
  window.addEventListener('pointercancel', onPointerUp)
}

function onPointerMove(event) {
  const candidate = dragCandidate
  if (!candidate) return

  const distance = Math.hypot(event.clientX - candidate.startX, event.clientY - candidate.startY)

  if (!candidate.moved && distance > 7) {
    candidate.moved = true
    dragging.value = { token: candidate.token, source: candidate.source }
    ghost.visible = true
    ghost.word = candidate.token.word
    ghost.x = event.clientX
    ghost.y = event.clientY
  }

  if (!candidate.moved) return
  if (event.cancelable) event.preventDefault()

  // Призрак токена удерживаем в пределах вьюпорта: на узких экранах
  // длинное слово не уезжает за край и не вызывает горизонтальный скролл.
  ghost.x = clamp(event.clientX, 56, window.innerWidth - 56)
  ghost.y = clamp(event.clientY, 32, window.innerHeight - 32)
  updateHover(event.clientX, event.clientY)
}

function onPointerUp() {
  window.removeEventListener('pointermove', onPointerMove)
  window.removeEventListener('pointerup', onPointerUp)
  window.removeEventListener('pointercancel', onPointerUp)

  const candidate = dragCandidate
  dragCandidate = null

  if (candidate?.moved) {
    suppressClick.value = true
    clearTimeout(suppressTimer)
    suppressTimer = setTimeout(() => { suppressClick.value = false }, 90)

    const target = hoverTarget.value
    const gap = hoverGap.value
    const token = candidate.token

    if (candidate.source === 'bank' && target === 'phrase' && gap !== null) {
      addToken(token, gap)
    } else if (candidate.source === 'phrase' && target === 'bank') {
      removeToken(token)
    } else if (candidate.source === 'phrase' && target === 'phrase' && gap !== null) {
      moveWithinPhrase(token, gap)
    }
  }

  dragging.value = null
  hoverTarget.value = ''
  hoverGap.value = null
  activeId.value = null
  ghost.visible = false
}

function updateHover(x, y) {
  const phraseRect = phraseEl.value?.getBoundingClientRect()
  const bankRect = bankEl.value?.getBoundingClientRect()

  if (isInside(phraseRect, x, y, 26)) {
    hoverTarget.value = 'phrase'
    hoverGap.value = gapFromPoint(x, y)
    return
  }

  if (isInside(bankRect, x, y, 18)) {
    hoverTarget.value = 'bank'
    hoverGap.value = null
    return
  }

  hoverTarget.value = ''
  hoverGap.value = null
}

function isInside(rect, x, y, padding = 0) {
  if (!rect) return false
  return (
    x >= rect.left - padding &&
    x <= rect.right + padding &&
    y >= rect.top - padding &&
    y <= rect.bottom + padding
  )
}

function gapFromPoint(x, y) {
  const elements = phrase.value
    .map((token) => phraseTokenEls.get(token.id))
    .filter(Boolean)

  if (!elements.length) return 0

  for (let index = 0; index < elements.length; index += 1) {
    const rect = elements[index].getBoundingClientRect()
    if (y < rect.bottom) {
      if (x < rect.left + rect.width / 2) return index
    }
  }

  return phrase.value.length
}

function isDropBefore(index) {
  return Boolean(dragging.value) && hoverTarget.value === 'phrase' && hoverGap.value === index
}

onUnmounted(() => {
  window.removeEventListener('pointermove', onPointerMove)
  window.removeEventListener('pointerup', onPointerUp)
  window.removeEventListener('pointercancel', onPointerUp)
  clearTimeout(suppressTimer)
})
</script>

<style scoped>
.token-chip {
  -webkit-tap-highlight-color: transparent;
  touch-action: none;
  max-width: 100%;
}

.token-chip:disabled {
  touch-action: manipulation;
}

.token-in-drag {
  opacity: 0.35;
  transform: scale(0.96);
}

.phrase-token::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background:
    radial-gradient(circle at 20% 0%, rgba(255, 255, 255, 0.18), transparent 42%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.028) 0px,
      rgba(255, 255, 255, 0.028) 1px,
      transparent 1px,
      transparent 4px
    );
  pointer-events: none;
}

.bank-token::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background: repeating-linear-gradient(
    0deg,
    rgba(255, 255, 255, 0.02) 0px,
    rgba(255, 255, 255, 0.02) 1px,
    transparent 1px,
    transparent 4px
  );
  pointer-events: none;
}

.drop-before::after,
.drop-line {
  content: '';
  display: block;
  width: 3px;
  align-self: stretch;
  min-height: 34px;
  border-radius: 999px;
  background: linear-gradient(180deg, #fef08a, #f59e0b);
  box-shadow: 0 0 10px rgba(251, 191, 36, 0.9), 0 0 22px rgba(245, 158, 11, 0.5);
}

.drop-before::after {
  position: absolute;
  left: -7px;
  top: 3px;
  bottom: 3px;
  width: 3px;
  min-height: 0;
}

.bank-hover {
  border-color: rgba(251, 191, 36, 0.55);
  background: rgba(120, 53, 15, 0.16);
  box-shadow: inset 0 0 24px rgba(245, 158, 11, 0.08), 0 0 20px -8px rgba(245, 158, 11, 0.3);
}

.token-pop-enter-active,
.token-pop-leave-active {
  transition: opacity 0.18s ease, transform 0.18s cubic-bezier(0.16, 1, 0.3, 1);
}

.token-pop-enter-from,
.token-pop-leave-to {
  opacity: 0;
  transform: scale(0.82) translateY(4px);
}

.token-pop-move {
  transition: transform 0.18s cubic-bezier(0.16, 1, 0.3, 1);
}

.builder-wrong .phrase-line {
  animation: builder-shake 0.42s cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
}

@keyframes builder-shake {
  10%, 90% { transform: translateX(-1px); }
  20%, 80% { transform: translateX(2px); }
  30%, 50%, 70% { transform: translateX(-4px); }
  40%, 60% { transform: translateX(4px); }
}

/* Уважаем системную настройку «уменьшить движение» */
@media (prefers-reduced-motion: reduce) {
  .token-pop-enter-active,
  .token-pop-leave-active,
  .token-pop-move {
    transition: none !important;
  }

  .builder-wrong .phrase-line {
    animation: none !important;
  }
}

.drag-ghost {
  position: fixed;
  top: 0;
  left: 0;
  z-index: 9999;
  pointer-events: none;
  max-width: min(72vw, 320px);
  overflow-wrap: anywhere;
  border-radius: 0.75rem;
  border: 1px solid rgba(253, 230, 138, 0.85);
  background: linear-gradient(180deg, rgba(180, 83, 9, 0.98), rgba(88, 34, 8, 0.98));
  padding: 0.6rem 0.9rem;
  color: #fffbeb;
  font-size: 0.875rem;
  font-weight: 800;
  line-height: 1.2;
  box-shadow: 0 18px 40px -12px rgba(0, 0, 0, 0.9), 0 0 24px rgba(245, 158, 11, 0.35);
  transform-origin: center;
}
</style>
