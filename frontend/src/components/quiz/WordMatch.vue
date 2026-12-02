<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\frontend\src\components\quiz\WordMatch.vue -->
  <div class="match-root relative w-full">
    <div class="mb-2 flex items-end justify-between gap-2 px-1">
      <div class="min-w-0">
        <p class="font-['Cinzel',serif] text-[9px] font-black uppercase tracking-[0.22em] text-amber-400/75 sm:text-[10px]">
          Соединение пар
        </p>
        <p class="mt-0.5 text-[10px] text-amber-200/35">
          Коснитесь слова, затем его перевода
        </p>
      </div>
      <button
        v-if="pairs.length"
        type="button"
        class="shrink-0 rounded-lg border border-amber-700/40 bg-amber-950/50 px-2.5 py-1 text-[10px] font-bold text-amber-300/80 transition hover:border-amber-400/60 hover:text-amber-200 active:scale-95 disabled:opacity-40"
        :disabled="isLocked"
        @click="resetPairs"
      >
        Разорвать
      </button>
    </div>

    <div class="grid grid-cols-2 gap-2.5 sm:gap-4">
      <!-- Левая колонка: термины -->
      <div class="flex min-w-0 flex-col gap-2">
        <p class="mb-0.5 text-center text-[9px] font-black uppercase tracking-[0.2em] text-amber-400/50">
          Слова
        </p>
        <button
          v-for="entry in leftItems"
          :key="`left-${entry.key}`"
          type="button"
          class="match-chip group relative flex min-h-[52px] w-full touch-manipulation select-none items-start gap-2 rounded-xl border px-3 py-2.5 text-left text-[13px] font-bold leading-tight transition-all duration-150 active:scale-[0.97] sm:min-h-[64px] sm:px-4 sm:py-3.5 sm:text-[15px]"
          :class="chipClass(entry.key, pairIndexByKey(entry.key) !== null, 'key')"
          :disabled="isLocked"
          :aria-pressed="pairIndexByKey(entry.key) !== null"
          :aria-label="`Слово ${entry.key}. ${pairIndexByKey(entry.key) !== null ? 'Пара уже составлена' : 'Выбрать'}`"
          @click="onLeft(entry.key)"
          @contextmenu.prevent
        >
          <span
            class="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-md border text-[8px] font-black tabular-nums"
            :class="badgeClass(entry.key, pairIndexByKey(entry.key) !== null, 'key')"
            aria-hidden="true"
          >
            {{ pairIndexByKey(entry.key) !== null ? pairIndexByKey(entry.key) + 1 : '·' }}
          </span>
          <span class="min-w-0 flex-1 break-words [overflow-wrap:anywhere]">{{ entry.key }}</span>
        </button>
      </div>

      <!-- Правая колонка: переводы в детерминированно перемешанном порядке -->
      <div class="flex min-w-0 flex-col gap-2">
        <p class="mb-0.5 text-center text-[9px] font-black uppercase tracking-[0.2em] text-amber-400/50">
          Перевод
        </p>
        <button
          v-for="value in rightItems"
          :key="`right-${value}`"
          type="button"
          class="match-chip group relative flex min-h-[52px] w-full touch-manipulation select-none items-start gap-2 rounded-xl border px-3 py-2.5 text-left text-[13px] font-bold leading-tight transition-all duration-150 active:scale-[0.97] sm:min-h-[64px] sm:px-4 sm:py-3.5 sm:text-[15px]"
          :class="chipClass(value, pairIndexByValue(value) !== null, 'value')"
          :disabled="isLocked"
          :aria-pressed="pairIndexByValue(value) !== null"
          :aria-label="`Перевод ${value}. ${pairIndexByValue(value) !== null ? 'Пара уже составлена' : 'Выбрать'}`"
          @click="onRight(value)"
          @contextmenu.prevent
        >
          <span
            class="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-md border text-[8px] font-black tabular-nums"
            :class="badgeClass(value, pairIndexByValue(value) !== null, 'value')"
            aria-hidden="true"
          >
            {{ pairIndexByValue(value) !== null ? pairIndexByValue(value) + 1 : '·' }}
          </span>
          <span class="min-w-0 flex-1 break-words [overflow-wrap:anywhere]">{{ value }}</span>
        </button>
      </div>
    </div>

    <p class="mt-2.5 flex items-center justify-center gap-1.5 text-center text-[10px] font-semibold text-amber-200/40">
      <span>🔗</span>
      <span>
        Соединено пар:
        <span class="tabular-nums text-amber-300/85">{{ pairs.length }}</span>
        / {{ entries.length }}
      </span>
    </p>

    <p class="sr-only" role="status" aria-live="polite">{{ announcement }}</p>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  entries: { type: Array, default: () => [] },
  modelValue: { type: Array, default: () => [] },
  disabled: { type: Boolean, default: false },
  status: { type: String, default: '' },
  correctAnswer: { type: String, default: '' },
  resetKey: { type: [String, Number], default: 0 },
  seed: { type: [String, Number], default: '' }
})

const emit = defineEmits(['update:modelValue', 'paired', 'unpaired'])

const selectedKey = ref(null)

const pairs = computed(() => (Array.isArray(props.modelValue) ? props.modelValue : []))
const isLocked = computed(() => props.disabled || props.status === 'correct')

const leftItems = computed(() =>
  props.entries.map((entry) => ({ key: String(entry.key), value: String(entry.value) }))
)

const optionsKey = computed(() =>
  leftItems.value.map((entry) => `${entry.key}\u0001${entry.value}`).join('\u0002')
)

const seedValue = computed(() => String(props.seed || optionsKey.value || 'mkp'))

// Детерминированное перемешивание: при повторном открытии задания
// переводы остаются на тех же местах, что важно для запоминания.
const rightItems = computed(() => {
  const values = leftItems.value.map((entry) => entry.value)
  if (values.length < 2) return values
  return shuffle(values, seedValue.value)
})

const correctPairs = computed(() => {
  return String(props.correctAnswer || '')
    .split(',')
    .map((chunk) => chunk.trim())
    .filter(Boolean)
    .map((chunk) => {
      const separator = chunk.indexOf(':')
      if (separator === -1) return null
      return {
        key: normalize(chunk.slice(0, separator)),
        value: normalize(chunk.slice(separator + 1))
      }
    })
    .filter(Boolean)
})

const announcement = computed(() => {
  if (!props.entries.length) return 'Пары для соединения отсутствуют'
  return `Соединено пар: ${pairs.value.length} из ${props.entries.length}`
})

watch(
  [() => props.resetKey, optionsKey],
  () => {
    selectedKey.value = null
  }
)

function normalize(value) {
  return String(value ?? '')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase()
}

function shuffle(values, seedSource) {
  let seed = 0
  for (let i = 0; i < seedSource.length; i += 1) {
    seed = (seed * 31 + seedSource.charCodeAt(i)) >>> 0
  }

  const random = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0
    return seed / 4294967296
  }

  const shuffled = [...values]
  for (let i = shuffled.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1))
    const tmp = shuffled[i]
    shuffled[i] = shuffled[j]
    shuffled[j] = tmp
  }

  // Гарантируем, что перемешанный список отличается от исходного
  if (shuffled.every((value, index) => value === values[index])) {
    shuffled.push(shuffled.shift())
  }

  return shuffled
}

function pairIndexByKey(key) {
  const index = pairs.value.findIndex((pair) => pair.key === key)
  return index === -1 ? null : index
}

function pairIndexByValue(value) {
  const index = pairs.value.findIndex((pair) => pair.value === value)
  return index === -1 ? null : index
}

function isWrongPair(key, value) {
  if (props.status !== 'wrong' || !correctPairs.value.length) return false
  const expected = correctPairs.value.find((pair) => pair.key === normalize(key))
  if (!expected) return true
  return expected.value !== normalize(value)
}

function chipClass(text, isPaired, mode = 'key') {
  if (isPaired) {
    const pair = pairs.value.find(
      (item) => (mode === 'key' ? item.key === text : item.value === text)
    )
    const wrong = pair ? isWrongPair(pair.key, pair.value) : false
    if (wrong) {
      return 'border-red-400/80 bg-[linear-gradient(180deg,rgba(127,29,29,.8),rgba(53,10,10,.95))] text-red-50 shadow-[0_0_16px_-4px_rgba(239,68,68,.45),inset_0_1px_0_rgba(255,255,255,.08)]'
    }
    return 'border-emerald-400/80 bg-[linear-gradient(180deg,rgba(6,78,59,.8),rgba(3,38,28,.96))] text-emerald-50 shadow-[0_0_16px_-4px_rgba(16,185,129,.4),inset_0_1px_0_rgba(255,255,255,.1)]'
  }

  if (mode === 'key' && selectedKey.value === text) {
    return 'border-amber-300/90 bg-[linear-gradient(180deg,rgba(120,53,15,.88),rgba(66,28,7,.96))] text-amber-50 shadow-[0_0_0_1px_rgba(251,191,36,.32),0_0_18px_-4px_rgba(245,158,11,.5)] sm:-translate-y-0.5'
  }

  return 'border-amber-800/65 bg-[linear-gradient(180deg,rgba(40,24,13,.9),rgba(20,12,6,.96))] text-amber-50/85 shadow-[0_4px_12px_rgba(0,0,0,.55),inset_0_1px_0_rgba(255,255,255,.06)] hover:-translate-y-0.5 hover:border-amber-400/70'
}

function badgeClass(text, isPaired, mode = 'key') {
  if (isPaired) {
    const pair = pairs.value.find(
      (item) => (mode === 'key' ? item.key === text : item.value === text)
    )
    if (pair && isWrongPair(pair.key, pair.value)) {
      return 'border-red-300/50 bg-red-500/20 text-red-200'
    }
    return 'border-emerald-300/50 bg-emerald-400/20 text-emerald-200'
  }
  if (mode === 'key' && selectedKey.value === text) {
    return 'border-amber-200/60 bg-amber-400/25 text-amber-100'
  }
  return 'border-amber-700/40 bg-black/25 text-amber-300/50'
}

function emitPairs(next) {
  emit('update:modelValue', next)
}

function onLeft(key) {
  if (isLocked.value) return

  const existing = pairs.value.find((pair) => pair.key === key)
  if (existing) {
    emitPairs(pairs.value.filter((pair) => pair.key !== key))
    if (selectedKey.value === key) selectedKey.value = null
    emit('unpaired', existing)
    return
  }

  selectedKey.value = selectedKey.value === key ? null : key
}

function onRight(value) {
  if (isLocked.value) return

  const existing = pairs.value.find((pair) => pair.value === value)
  if (existing) {
    emitPairs(pairs.value.filter((pair) => pair.value !== value))
    emit('unpaired', existing)
    return
  }

  if (!selectedKey.value) return

  const next = pairs.value.filter((pair) => pair.key !== selectedKey.value)
  const pair = { key: selectedKey.value, value }
  next.push(pair)

  emitPairs(next)
  emit('paired', pair)
  selectedKey.value = null
}

function resetPairs() {
  if (isLocked.value || !pairs.value.length) return
  emitPairs([])
  selectedKey.value = null
}
</script>

<style scoped>
.match-chip {
  -webkit-tap-highlight-color: transparent;
  max-width: 100%;
}

.match-chip::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background:
    radial-gradient(circle at 18% 0%, rgba(255, 255, 255, 0.08), transparent 40%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.02) 0px,
      rgba(255, 255, 255, 0.02) 1px,
      transparent 1px,
      transparent 5px
    );
  pointer-events: none;
}

.match-chip:disabled {
  cursor: default;
}

@media (prefers-reduced-motion: reduce) {
  .match-chip {
    transition: none !important;
  }
}
</style>
