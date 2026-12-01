<template>
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="open && authStore.isTeacher"
        class="fixed inset-0 z-[260] bg-black/75 backdrop-blur-sm"
        @click="$emit('close')"
      ></div>
    </Transition>

    <Transition name="teacher-slide">
      <aside
        v-if="open && authStore.isTeacher"
        class="fixed inset-y-0 right-0 z-[270] flex w-80 max-w-[90vw] flex-col border-l border-amber-500/45 bg-[linear-gradient(180deg,#23150b_0%,#120a05_60%,#090502_100%)] text-amber-50 shadow-[-20px_0_60px_rgba(0,0,0,0.9)]"
        role="dialog"
        aria-modal="true"
        aria-label="Меню преподавателя"
      >
        <header class="flex items-center justify-between border-b border-amber-700/40 bg-black/30 px-5 py-4">
          <div class="flex items-center gap-3">
            <span class="flex h-10 w-10 items-center justify-center rounded-xl border border-purple-400/50 bg-purple-950/60 text-xl shadow-[0_0_16px_rgba(168,85,247,0.3)]">
              🧙‍♂️
            </span>
            <div>
              <p class="font-['Cinzel',serif] text-sm font-black text-amber-100">Меню наставника</p>
              <p class="text-[10px] font-bold uppercase tracking-wider text-purple-300/80">
                RBAC · {{ authStore.userRole }}
              </p>
            </div>
          </div>
          <button
            type="button"
            class="flex h-8 w-8 items-center justify-center rounded-lg border border-amber-700/50 bg-black/40 text-xs text-amber-300 transition hover:border-amber-400 hover:text-amber-100"
            aria-label="Закрыть меню наставника"
            @click="$emit('close')"
          >
            ✕
          </button>
        </header>

        <div class="flex-1 space-y-2 overflow-y-auto p-4">
          <p class="px-2 pb-1 text-[10px] font-black uppercase tracking-[0.2em] text-amber-400/70">
            Разделы студии A1–C2
          </p>

          <button
            v-for="item in sections"
            :key="item.tab"
            type="button"
            class="flex w-full items-center gap-3 rounded-2xl border border-amber-700/35 bg-black/30 px-4 py-3 text-left transition hover:border-amber-400/65 hover:bg-amber-950/35 active:scale-[0.98]"
            @click="goToTab(item.tab)"
          >
            <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-amber-600/40 bg-amber-950/60 text-lg">
              {{ item.icon }}
            </span>
            <span class="min-w-0 flex-1">
              <span class="block text-xs font-black text-amber-100">{{ item.label }}</span>
              <span class="block truncate text-[10px] text-amber-200/50">{{ item.desc }}</span>
            </span>
            <span class="text-xs text-amber-400/70">➔</span>
          </button>

          <div class="my-3 h-px bg-amber-700/30"></div>

          <p class="px-2 pb-1 text-[10px] font-black uppercase tracking-[0.2em] text-amber-400/70">
            Быстрый переход по уровням
          </p>
          <div class="grid grid-cols-3 gap-2 px-1">
            <button
              v-for="lvl in ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']"
              :key="lvl"
              type="button"
              class="rounded-xl border border-amber-700/50 bg-amber-950/40 py-2 font-['Cinzel',serif] text-xs font-black text-amber-200 transition hover:border-amber-400 hover:bg-amber-900/50"
              @click="goToLevel(lvl)"
            >
              {{ lvl }}
            </button>
          </div>
        </div>

        <footer class="border-t border-amber-700/40 bg-black/30 p-4">
          <button
            type="button"
            class="flex w-full items-center justify-center gap-2 rounded-xl border border-amber-300/60 bg-gradient-to-r from-amber-600 to-amber-500 py-2.5 font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-950 shadow transition hover:brightness-110"
            @click="goToTab('courses', true)"
          >
            <span>✨</span>
            <span>Создать новый урок</span>
          </button>
        </footer>
      </aside>
    </Transition>
  </Teleport>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

defineProps({
  open: { type: Boolean, default: false }
})

const emit = defineEmits(['close'])
const router = useRouter()
const authStore = useAuthStore()

const sections = [
  { tab: 'courses', icon: '📚', label: 'Курсы A1–C2 и редактор', desc: 'Уроки, теория, 6 типов вопросов и TTS' },
  { tab: 'analytics', icon: '📊', label: 'Аналитика и сложные вопросы', desc: 'Точность по уровням и проблемные темы' },
  { tab: 'students', icon: '🎓', label: 'Управление учениками', desc: 'Поиск, прогресс, бонус XP и жизни' },
  { tab: 'announcement', icon: '📢', label: 'Объявление в таверне', desc: 'Баннер дня на главной странице' },
  { tab: 'io', icon: '📦', label: 'Импорт / Экспорт JSON', desc: 'Резервная копия и перенос курсов' }
]

function goToTab(tab, createNew = false) {
  emit('close')
  router.push({ path: '/teacher', query: { tab, ...(createNew ? { action: 'new' } : {}) } })
}

function goToLevel(level) {
  emit('close')
  router.push({ path: '/teacher', query: { tab: 'courses', level } })
}
</script>

<style scoped>
.teacher-slide-enter-active,
.teacher-slide-leave-active {
  transition: transform 0.26s cubic-bezier(0.16, 1, 0.3, 1);
}
.teacher-slide-enter-from,
.teacher-slide-leave-to {
  transform: translateX(100%);
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
