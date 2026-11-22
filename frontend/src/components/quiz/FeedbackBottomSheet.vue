<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\frontend\src\components\quiz\FeedbackBottomSheet.vue -->
  <footer
    class="feedback-sheet fixed inset-x-0 bottom-0 z-40 border-t px-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] pt-3 backdrop-blur-[2px] transition-colors duration-300 sm:px-6 sm:pb-4 sm:pt-4"
    :class="sheetClass"
    :data-state="state"
    role="status"
    aria-live="polite"
  >
    <!-- Ручка листа: подсказывает, что панель прижата к низу экрана -->
    <div class="sheet-grip mx-auto mb-2 h-1 w-10 rounded-full bg-amber-500/25 sm:hidden" aria-hidden="true"></div>

    <div class="mx-auto flex w-full max-w-4xl flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between sm:gap-4">
      <div class="flex min-w-0 items-start gap-2.5 sm:items-center sm:gap-3">
        <div
          :key="state"
          class="sheet-icon flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border text-lg shadow-[inset_0_1px_0_rgba(255,255,255,.08)] sm:h-11 sm:w-11 sm:text-xl"
          :class="iconClass"
          aria-hidden="true"
        >
          {{ icon }}
        </div>

        <div class="min-w-0 flex-1">
          <div class="flex flex-wrap items-center gap-x-2 gap-y-1">
            <p class="font-['Cinzel',serif] text-[11px] font-black leading-tight text-amber-50 sm:text-sm">
              {{ displayTitle }}
            </p>
            <span
              v-if="state === 'correct' && xp > 0"
              class="rounded-full border border-emerald-300/35 bg-emerald-500/20 px-2 py-0.5 text-[9px] font-black tabular-nums text-emerald-200"
            >
              +{{ xp }} XP
            </span>
          </div>
          <p class="mt-0.5 break-words text-[10px] leading-snug text-amber-100/55 [overflow-wrap:anywhere] sm:text-xs">
            {{ displayText }}
          </p>
          <p
            v-if="state === 'wrong' && correctAnswer"
            class="mt-1 break-words rounded-lg border border-red-400/20 bg-black/25 px-2 py-1 text-[10px] leading-snug text-red-100/80 [overflow-wrap:anywhere] sm:text-[11px]"
          >
            <span class="font-bold text-red-200/90">Эталон:</span> «{{ correctAnswer }}»
          </p>

          <!-- Быстрая кнопка «В словарь» прямо на экране обратной связи (День 19) -->
          <div v-if="(state === 'correct' || state === 'wrong') && (correctAnswer || wordToSave)" class="mt-2">
            <AddToDictionaryBtn
              :word="wordToSave || correctAnswer"
              :translation="translationToSave || displayText"
            />
          </div>
        </div>
      </div>

      <button
        ref="actionButton"
        type="button"
        class="flex min-h-[48px] w-full shrink-0 items-center justify-center gap-2 rounded-xl border px-5 py-3 font-['Cinzel',serif] text-[11px] font-black uppercase tracking-wider transition-all duration-200 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-45 sm:min-h-[50px] sm:w-auto sm:min-w-[210px] sm:text-xs"
        :class="buttonClass"
        :disabled="disabled || loading"
        @click="$emit('action')"
      >
        <span v-if="loading" class="h-3.5 w-3.5 animate-spin rounded-full border-2 border-current border-t-transparent"></span>
        <span>{{ loading ? 'Проверяем...' : (actionLabel || 'Проверить ответ') }}</span>
        <span v-if="!loading && actionIcon" class="text-sm" aria-hidden="true">{{ actionIcon }}</span>
      </button>
    </div>
  </footer>
</template>

<script setup>
import { computed, ref } from 'vue'
import AddToDictionaryBtn from '../common/AddToDictionaryBtn.vue'

const props = defineProps({
  state: { type: String, default: 'idle' },
  title: { type: String, default: '' },
  text: { type: String, default: '' },
  actionLabel: { type: String, default: 'Проверить ответ' },
  actionIcon: { type: String, default: '⚜' },
  disabled: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  xp: { type: Number, default: 0 },
  correctAnswer: { type: String, default: '' },
  wordToSave: { type: String, default: '' },
  translationToSave: { type: String, default: '' }
})

defineEmits(['action'])

const actionButton = ref(null)

const icon = computed(() => {
  const map = {
    checking: '⏳',
    correct: '🎉',
    wrong: '❌',
    network: '📡',
    idle: '⚜'
  }
  return map[props.state] || map.idle
})

const displayTitle = computed(() => {
  if (props.title) return props.title
  const map = {
    checking: 'Трактирщик проверяет карту...',
    correct: 'Верно! Заклинание сработало',
    wrong: 'Ошибка! Потеряно сердце',
    network: 'Связь с гильдией прервана',
    idle: 'Готовы открыть карту?'
  }
  return map[props.state] || map.idle
})

const displayText = computed(() => {
  if (props.text) return props.text
  const map = {
    checking: 'Секунда, сверяем ответ с древними свитками.',
    correct: 'Отличная работа. Можно двигаться дальше.',
    wrong: 'Попробуйте ещё раз — правильный ответ останется в памяти.',
    network: 'Проверьте соединение и повторите попытку: жизнь не списана.',
    idle: 'Выберите ответ и нажмите «Проверить».'
  }
  return map[props.state] || map.idle
})

const sheetClass = computed(() => {
  switch (props.state) {
    case 'checking':
      return 'border-amber-500/40 bg-[linear-gradient(180deg,rgba(45,26,10,.97),rgba(16,9,4,.99))] shadow-[0_-16px_40px_rgba(0,0,0,.7),0_-4px_24px_-12px_rgba(245,158,11,.35)]'
    case 'network':
      return 'border-sky-500/40 bg-[linear-gradient(180deg,rgba(8,47,73,.94),rgba(4,20,32,.99))] shadow-[0_-16px_40px_rgba(0,0,0,.7)]'
    case 'correct':
      return 'border-emerald-400/45 bg-[linear-gradient(180deg,rgba(6,78,59,.9),rgba(3,32,25,.99))] shadow-[0_-16px_40px_rgba(0,0,0,.7),0_-4px_24px_-10px_rgba(16,185,129,.4)]'
    case 'wrong':
      return 'border-red-400/45 bg-[linear-gradient(180deg,rgba(127,29,29,.78),rgba(45,8,8,.99))] shadow-[0_-16px_40px_rgba(0,0,0,.7),0_-4px_24px_-10px_rgba(239,68,68,.35)]'
    default:
      return 'border-amber-700/35 bg-[linear-gradient(180deg,rgba(18,11,6,.97),rgba(8,5,3,.99))] shadow-[0_-16px_40px_rgba(0,0,0,.65)]'
  }
})

const iconClass = computed(() => {
  switch (props.state) {
    case 'checking':
      return 'border-amber-500/40 bg-amber-950/55 text-amber-300'
    case 'network':
      return 'border-sky-500/40 bg-sky-950/55 text-sky-300'
    case 'correct':
      return 'border-emerald-400/50 bg-emerald-950/60 text-emerald-300'
    case 'wrong':
      return 'border-red-400/50 bg-red-950/60 text-red-300'
    default:
      return 'border-amber-600/40 bg-amber-950/45 text-amber-300/80'
  }
})

const buttonClass = computed(() => {
  switch (props.state) {
    case 'network':
      return 'border-sky-400/60 bg-sky-500/20 text-sky-100 shadow-[0_8px_24px_-12px_rgba(14,165,233,.5)] hover:bg-sky-500/30'
    case 'correct':
      return 'border-emerald-300/60 bg-[linear-gradient(180deg,#34d399_0%,#059669_58%,#064e3b_100%)] text-emerald-950 shadow-[0_8px_24px_-10px_rgba(16,185,129,.6)] hover:brightness-110'
    case 'wrong':
      return 'border-red-300/60 bg-[linear-gradient(180deg,#dc2626_0%,#991b1b_58%,#581111_100%)] text-red-50 shadow-[0_8px_24px_-10px_rgba(239,68,68,.55)] hover:brightness-110'
    default:
      return 'border-amber-300/60 bg-[linear-gradient(180deg,#fbbf24_0%,#d97706_58%,#92400e_100%)] text-amber-950 shadow-[0_8px_24px_-10px_rgba(245,158,11,.65),inset_0_1px_0_rgba(255,255,255,.45)] hover:brightness-110'
  }
})

function focusAction() {
  actionButton.value?.focus?.()
}

defineExpose({ focusAction })
</script>

<style scoped>
.feedback-sheet {
  animation: sheet-rise 0.28s cubic-bezier(0.16, 1, 0.3, 1) both;
}

@keyframes sheet-rise {
  from {
    transform: translateY(14px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.sheet-icon {
  animation: icon-pop 0.3s cubic-bezier(0.16, 1, 0.3, 1) both;
}

@keyframes icon-pop {
  0% { transform: scale(0.82); }
  60% { transform: scale(1.06); }
  100% { transform: scale(1); }
}

@media (prefers-reduced-motion: reduce) {
  .feedback-sheet,
  .sheet-icon {
    animation: none !important;
  }
}
</style>
