<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\frontend\src\components\quiz\GrammarModal.vue -->
  <Teleport to="body">
    <Transition name="grammar">
      <div
        v-if="open"
        class="fixed inset-0 z-[120] flex items-end justify-center sm:items-center"
        role="dialog"
        aria-modal="true"
        aria-labelledby="grammar-modal-title"
        @click.self="close"
      >
        <!-- Затемнённый фон: закрывает справку по касанию вне панели -->
        <div class="absolute inset-0 bg-black/75 backdrop-blur-sm" aria-hidden="true" @click="close"></div>

        <section
          ref="panel"
          class="grammar-panel relative flex max-h-[88vh] w-full flex-col overflow-hidden rounded-t-3xl border border-amber-500/40 bg-[linear-gradient(180deg,rgba(42,25,13,.99)_0%,rgba(20,12,6,.99)_62%,rgba(10,6,3,1)_100%)] text-amber-50 shadow-[0_-24px_70px_rgba(0,0,0,.9),0_0_40px_-10px_rgba(245,158,11,.3)] sm:max-h-[86vh] sm:max-w-2xl sm:rounded-3xl sm:border-amber-600/45"
        >
          <!-- Ручка нижнего листа (только для мобильных) -->
          <div class="mx-auto mt-2 h-1 w-12 shrink-0 rounded-full bg-amber-500/30 sm:hidden" aria-hidden="true"></div>

          <header class="flex shrink-0 items-start gap-3 border-b border-amber-800/35 px-4 py-3.5 sm:px-6 sm:py-4">
            <div class="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl border border-amber-400/35 bg-[radial-gradient(circle,#78350f_0%,#1c120c_100%)] text-xl shadow-[0_0_18px_rgba(212,175,55,.25)] sm:h-12 sm:w-12 sm:text-2xl">
              {{ note.icon || '📖' }}
            </div>
            <div class="min-w-0 flex-1">
              <p class="font-['Cinzel',serif] text-[9px] font-black uppercase tracking-[0.22em] text-amber-400/70 sm:text-[10px]">
                Грамматическая справка
              </p>
              <h2 id="grammar-modal-title" class="mt-0.5 break-words font-['Cinzel',serif] text-base font-black leading-tight text-amber-50 [overflow-wrap:anywhere] sm:text-lg">
                {{ note.title }}
              </h2>
              <p class="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[10px] font-semibold text-amber-200/45 sm:text-[11px]">
                <span>{{ note.subtitle }}</span>
                <span v-if="note.level" class="rounded-full border border-amber-600/35 bg-amber-950/60 px-1.5 py-0.5 text-[9px] tabular-nums">
                  {{ note.level }}
                </span>
              </p>
            </div>
            <button
              ref="closeButton"
              type="button"
              class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-amber-700/50 bg-amber-950/60 text-sm text-amber-300/80 transition hover:border-red-400/60 hover:text-red-300 active:scale-95"
              aria-label="Закрыть грамматическую справку"
              @click="close"
            >
              ✕
            </button>
          </header>

          <div class="modal-scroll min-h-0 flex-1 overflow-y-auto overscroll-contain px-4 py-4 sm:px-6 sm:py-5">
            <section
              v-for="(section, index) in note.sections"
              :key="index"
              class="mb-4 last:mb-0"
            >
              <h3 class="mb-1.5 flex items-center gap-1.5 font-['Cinzel',serif] text-[11px] font-black uppercase tracking-wider text-amber-300 sm:text-xs">
                <span class="text-[9px] text-amber-500/70">{{ String(index + 1).padStart(2, '0') }}</span>
                {{ section.heading }}
              </h3>
              <p
                v-for="(paragraph, pIndex) in section.body"
                :key="pIndex"
                class="mb-1.5 break-words text-[12px] leading-relaxed text-amber-100/75 [overflow-wrap:anywhere] sm:text-[13px]"
              >
                {{ paragraph }}
              </p>

              <ul v-if="section.examples?.length" class="mt-2 space-y-1.5">
                <li
                  v-for="(example, eIndex) in section.examples"
                  :key="eIndex"
                  class="rounded-xl border border-amber-800/40 bg-black/30 px-3 py-2"
                >
                  <p class="break-words text-[12px] font-bold leading-snug text-amber-100 [overflow-wrap:anywhere] sm:text-[13px]">
                    {{ example.en }}
                  </p>
                  <p class="mt-0.5 break-words text-[10.5px] leading-snug text-amber-200/50 sm:text-[11.5px]">
                    {{ example.ru }}
                  </p>
                </li>
              </ul>
            </section>

            <div v-if="note.tip" class="mt-3 flex items-start gap-2 rounded-xl border-l-2 border-amber-400/70 bg-amber-950/40 px-3 py-2.5">
              <span class="shrink-0 text-sm">💡</span>
              <p class="break-words text-[11px] leading-relaxed text-amber-100/65 sm:text-xs">
                {{ note.tip }}
              </p>
            </div>
          </div>

          <footer class="shrink-0 border-t border-amber-800/35 bg-black/25 px-4 pb-[max(0.85rem,env(safe-area-inset-bottom))] pt-3 sm:px-6 sm:pb-4">
            <button
              type="button"
              class="flex min-h-[46px] w-full items-center justify-center gap-2 rounded-xl border border-amber-300/60 bg-[linear-gradient(180deg,#fbbf24_0%,#d97706_58%,#92400e_100%)] px-5 py-2.5 font-['Cinzel',serif] text-[11px] font-black uppercase tracking-wider text-amber-950 shadow-[0_8px_24px_-10px_rgba(245,158,11,.65),inset_0_1px_0_rgba(255,255,255,.45)] transition active:scale-[0.98] hover:brightness-110 sm:min-h-[48px]"
              @click="close"
            >
              Понятно, вернуться к заданию
            </button>
          </footer>
        </section>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, nextTick, onUnmounted, ref, watch } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  note: { type: Object, default: null }
})

const emit = defineEmits(['close'])

const closeButton = ref(null)
const panel = ref(null)
let previousOverflow = ''

const note = computed(() => ({
  icon: '📖',
  title: 'Грамматическая справка',
  subtitle: 'Grammar reference',
  level: '',
  sections: [],
  tip: '',
  ...(props.note || {})
}))

function close() {
  emit('close')
}

function onKeydown(event) {
  if (!props.open) return

  if (event.key === 'Escape') {
    event.preventDefault()
    close()
    return
  }

  // Простейшая ловушка фокуса: Tab не уводит за пределы модального окна
  if (event.key === 'Tab' && panel.value) {
    const focusable = panel.value.querySelectorAll(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    )
    if (!focusable.length) return

    const first = focusable[0]
    const last = focusable[focusable.length - 1]

    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault()
      last.focus()
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault()
      first.focus()
    }
  }
}

function lockScroll() {
  previousOverflow = document.body.style.overflow
  document.body.style.overflow = 'hidden'
  window.addEventListener('keydown', onKeydown)
}

function unlockScroll() {
  document.body.style.overflow = previousOverflow
  window.removeEventListener('keydown', onKeydown)
}

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      lockScroll()
      nextTick(() => closeButton.value?.focus?.())
    } else {
      unlockScroll()
    }
  }
)

onUnmounted(unlockScroll)
</script>

<style scoped>
.modal-scroll {
  scrollbar-width: thin;
  scrollbar-color: rgba(180, 83, 9, 0.55) transparent;
}

.modal-scroll::-webkit-scrollbar {
  width: 6px;
}

.modal-scroll::-webkit-scrollbar-thumb {
  border-radius: 999px;
  background: rgba(180, 83, 9, 0.55);
}

.grammar-enter-active,
.grammar-leave-active {
  transition: opacity 0.22s ease;
}

.grammar-enter-active .grammar-panel,
.grammar-leave-active .grammar-panel {
  transition: transform 0.26s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.2s ease;
}

.grammar-enter-from,
.grammar-leave-to {
  opacity: 0;
}

.grammar-enter-from .grammar-panel,
.grammar-leave-to .grammar-panel {
  transform: translateY(24px) scale(0.98);
  opacity: 0;
}

@media (min-width: 640px) {
  .grammar-enter-from .grammar-panel,
  .grammar-leave-to .grammar-panel {
    transform: translateY(12px) scale(0.96);
  }
}

@media (prefers-reduced-motion: reduce) {
  .grammar-enter-active,
  .grammar-leave-active,
  .grammar-enter-active .grammar-panel,
  .grammar-leave-active .grammar-panel {
    transition: none !important;
  }
}
</style>
