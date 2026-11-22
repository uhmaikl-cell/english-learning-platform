<template>
  <div
    class="grid w-full gap-2.5 sm:gap-3"
    :class="gridClass"
    role="radiogroup"
    :aria-label="label"
  >
    <button
      v-for="(option, idx) in options"
      :key="`${idx}-${option}`"
      type="button"
      class="quiz-option group relative flex min-h-[58px] w-full touch-manipulation select-none gap-3 overflow-hidden rounded-2xl border px-3.5 py-3 text-left transition-all duration-200 active:scale-[0.985] sm:min-h-[64px] sm:px-4"
      :class="[optionClass(option), hasLongOptions ? 'items-start' : 'items-center']"
      :disabled="isDisabled"
      role="radio"
      :aria-checked="modelValue === option"
      :aria-label="`Вариант ${letterFor(idx)}: ${option}`"
      @click="selectOption(option)"
    >
      <!-- Мягкий световой акцент слева -->
      <span
        class="pointer-events-none absolute inset-y-2 left-0 w-[3px] rounded-full transition-all duration-200"
        :class="accentClass(option)"
      ></span>

      <!-- Латунная руна с буквой варианта -->
      <span
        class="relative z-10 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border font-['Cinzel',serif] text-[11px] font-black transition-all duration-200 sm:h-9 sm:w-9 sm:text-xs"
        :class="badgeClass(option)"
      >
        {{ letterFor(idx) }}
      </span>

      <!-- Текст варианта: масштабируется по длине и переносится даже на 320px -->
      <span
        class="relative z-10 min-w-0 flex-1 break-words font-semibold leading-snug [overflow-wrap:anywhere]"
        :class="optionTextClass(option)"
      >
        {{ option }}
      </span>

      <!-- Статусный значок -->
      <span
        v-if="showStateIcon(option)"
        class="relative z-10 flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[12px] font-black"
        :class="stateIconClass(option)"
        aria-hidden="true"
      >
        {{ isCorrectOption(option) ? '✓' : '✕' }}
      </span>
      <span
        v-else
        class="keyboard-hint relative z-10 hidden h-6 min-w-6 shrink-0 items-center justify-center rounded-md border border-amber-700/25 bg-black/25 px-1 font-mono text-[9px] font-bold text-amber-200/35 sm:flex"
        aria-hidden="true"
      >
        {{ idx + 1 }}
      </span>
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  options: { type: Array, default: () => [] },
  modelValue: { type: String, default: '' },
  disabled: { type: Boolean, default: false },
  status: { type: String, default: '' },
  correctAnswer: { type: String, default: '' },
  layout: { type: String, default: 'auto' },
  label: { type: String, default: 'Варианты ответа' }
})

const emit = defineEmits(['update:modelValue'])

const isCompact = computed(() => {
  if (!props.options.length) return false
  return props.options.every((option) => String(option).length <= 30)
})

// Длинные формулировки получают уменьшенный кегль и выравнивание по верхнему краю,
// чтобы текст не «разъезжался» и не выходил за границы карточки на смартфоне.
const hasLongOptions = computed(() =>
  props.options.some((option) => String(option).length > 44)
)

function optionTextClass(option) {
  const length = String(option).length
  if (length > 96) return 'text-[12.5px] sm:text-[13.5px]'
  if (length > 56) return 'text-[13px] sm:text-sm'
  return 'text-[13.5px] sm:text-[15px]'
}

const gridClass = computed(() => {
  if (props.layout === 'single') return 'grid-cols-1'
  if (props.layout === 'double') return 'grid-cols-1 sm:grid-cols-2'
  return isCompact.value ? 'grid-cols-1 sm:grid-cols-2' : 'grid-cols-1'
})

const isDisabled = computed(() => props.disabled || props.status === 'correct')

function letterFor(index) {
  return String.fromCharCode(65 + index)
}

function isSelected(option) {
  return props.modelValue === option
}

function isCorrectOption(option) {
  return Boolean(props.correctAnswer) && option === props.correctAnswer
}

function isWrongSelected(option) {
  return props.status === 'wrong' && isSelected(option) && !isCorrectOption(option)
}

function showStateIcon(option) {
  if (props.status === 'correct') return isCorrectOption(option)
  if (props.status === 'wrong') return isCorrectOption(option) || isWrongSelected(option)
  return false
}

function selectOption(option) {
  if (isDisabled.value) return
  emit('update:modelValue', option)
}

function optionClass(option) {
  if (isCorrectOption(option) && (props.status === 'correct' || props.status === 'wrong')) {
    return 'border-emerald-400/90 bg-[linear-gradient(180deg,rgba(6,78,59,.85),rgba(2,44,34,.96))] text-emerald-50 shadow-[0_0_0_1px_rgba(52,211,153,.3),0_12px_28px_-12px_rgba(16,185,129,.65),inset_0_1px_0_rgba(255,255,255,.12)]'
  }
  if (isWrongSelected(option)) {
    return 'quiz-option-wrong border-red-500/90 bg-[linear-gradient(180deg,rgba(127,29,29,.82),rgba(55,10,10,.96))] text-red-50 shadow-[0_0_0_1px_rgba(248,113,113,.28),0_12px_26px_-12px_rgba(239,68,68,.6),inset_0_1px_0_rgba(255,255,255,.08)]'
  }
  if (isSelected(option)) {
    return 'border-amber-300/90 bg-[linear-gradient(180deg,rgba(120,53,15,.9),rgba(66,28,7,.97))] text-amber-50 shadow-[0_0_0_1px_rgba(251,191,36,.38),0_14px_30px_-12px_rgba(245,158,11,.6),inset_0_1px_0_rgba(255,255,255,.14)] sm:-translate-y-0.5'
  }
  return 'border-amber-800/70 bg-[linear-gradient(180deg,rgba(46,28,16,.9),rgba(22,13,8,.97))] text-amber-50/90 shadow-[0_6px_18px_-10px_rgba(0,0,0,.95),inset_0_1px_0_rgba(255,255,255,.06)] hover:-translate-y-0.5 hover:border-amber-400/80 hover:bg-[linear-gradient(180deg,rgba(66,40,22,.94),rgba(28,16,9,.98))] hover:shadow-[0_14px_28px_-12px_rgba(245,158,11,.35),inset_0_1px_0_rgba(255,255,255,.09)]'
}

function badgeClass(option) {
  if (isCorrectOption(option) && (props.status === 'correct' || props.status === 'wrong')) {
    return 'border-emerald-300/70 bg-gradient-to-br from-emerald-300 to-emerald-600 text-emerald-950 shadow-[0_0_14px_rgba(16,185,129,.45)]'
  }
  if (isWrongSelected(option)) {
    return 'border-red-300/60 bg-gradient-to-br from-red-400 to-red-700 text-white shadow-[0_0_12px_rgba(239,68,68,.35)]'
  }
  if (isSelected(option)) {
    return 'border-amber-200/80 bg-gradient-to-br from-amber-300 to-amber-600 text-amber-950 shadow-[0_0_14px_rgba(245,158,11,.4)]'
  }
  return 'border-amber-700/50 bg-amber-950/80 text-amber-300/80 group-hover:border-amber-500/60 group-hover:text-amber-200'
}

function accentClass(option) {
  if (isCorrectOption(option) && (props.status === 'correct' || props.status === 'wrong')) {
    return 'bg-emerald-400 shadow-[0_0_12px_rgba(52,211,153,.9)]'
  }
  if (isWrongSelected(option)) {
    return 'bg-red-500 shadow-[0_0_12px_rgba(239,68,68,.9)]'
  }
  if (isSelected(option)) {
    return 'bg-amber-300 shadow-[0_0_14px_rgba(251,191,36,.9)]'
  }
  return 'bg-amber-700/0 group-hover:bg-amber-500/70'
}

function stateIconClass(option) {
  if (isCorrectOption(option)) {
    return 'bg-emerald-400/90 text-emerald-950 shadow-[0_0_14px_rgba(52,211,153,.5)]'
  }
  return 'bg-red-500/90 text-white shadow-[0_0_12px_rgba(239,68,68,.45)]'
}
</script>

<style scoped>
.quiz-option::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background:
    radial-gradient(circle at 12% 0%, rgba(255, 255, 255, 0.08), transparent 34%),
    repeating-linear-gradient(
      90deg,
      rgba(255, 255, 255, 0.018) 0px,
      rgba(255, 255, 255, 0.018) 1px,
      transparent 1px,
      transparent 6px
    );
  opacity: 0.6;
  pointer-events: none;
}

.quiz-option:disabled {
  cursor: default;
}

.quiz-option:disabled:not(.quiz-option-wrong) {
  opacity: 0.92;
}

.quiz-option-wrong {
  animation: option-shake 0.42s cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
}

@keyframes option-shake {
  10%, 90% { transform: translateX(-1px); }
  20%, 80% { transform: translateX(2px); }
  30%, 50%, 70% { transform: translateX(-4px); }
  40%, 60% { transform: translateX(4px); }
}

@media (hover: none) {
  .keyboard-hint {
    display: none;
  }
}
</style>
