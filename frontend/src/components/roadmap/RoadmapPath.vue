<template>
  <div class="relative flex w-full flex-col items-center">
    <!-- Сводная карточка прогресса выбранного уровня -->
    <div class="level-ledger relative mb-4 w-full overflow-hidden rounded-2xl border border-amber-700/40 bg-[linear-gradient(180deg,rgba(34,20,11,.82),rgba(14,8,4,.9))] p-4 shadow-[inset_0_1px_0_rgba(255,255,255,.05)] sm:p-5">
      <div class="relative z-10 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div class="flex min-w-0 items-center gap-3">
          <!-- Гербовая печать уровня -->
          <div class="level-crest">
            <span class="level-crest-icon">{{ levelMeta.icon }}</span>
            <span class="level-crest-code">{{ levelMeta.code }}</span>
          </div>

          <div class="min-w-0">
            <h2 class="truncate font-['Cinzel',serif] text-base font-black text-amber-100 sm:text-lg">
              {{ levelMeta.name }}
            </h2>
            <p class="truncate text-[11px] text-amber-100/45">
              {{ levelMeta.subtitle }}
            </p>
          </div>
        </div>

        <!-- Статистика выполнения уровня -->
        <div class="flex items-center gap-4 text-[11px] font-semibold">
          <div class="flex flex-col items-start sm:items-end">
            <span class="text-[9px] uppercase tracking-[0.16em] text-amber-100/35">Завершено</span>
            <span class="text-sm font-black text-emerald-300">
              {{ completedCount }} <span class="text-emerald-300/40">/</span> {{ totalCount }}
            </span>
          </div>
          <div class="h-8 w-px bg-amber-600/20"></div>
          <div class="flex flex-col items-start sm:items-end">
            <span class="text-[9px] uppercase tracking-[0.16em] text-amber-100/35">Опыт</span>
            <span class="text-sm font-black text-amber-300">+{{ earnedXp }} XP</span>
          </div>
        </div>
      </div>

      <!-- Анимированный прогресс-бар уровня -->
      <div class="relative z-10 mt-3.5 w-full">
        <div class="mb-1.5 flex justify-between text-[10px] font-medium text-amber-100/40">
          <span>Освоение дорожки курса</span>
          <span class="font-black tabular-nums text-amber-300">{{ progressPercent }}%</span>
        </div>
        <div class="h-2.5 w-full overflow-hidden rounded-full border border-amber-900/70 bg-black/70 p-[2px] shadow-[inset_0_2px_6px_rgba(0,0,0,.9)]">
          <div
            class="relative h-full overflow-hidden rounded-full bg-[linear-gradient(90deg,#b45309,#d97706_35%,#f59e0b_65%,#fcd34d)] shadow-[0_0_12px_rgba(245,158,11,.5)] transition-all duration-700 ease-out"
            :style="{ width: `${progressPercent}%` }"
          >
            <span class="absolute inset-x-0 top-0 h-1/2 rounded-t-full bg-white/20"></span>
          </div>
        </div>
      </div>
    </div>

    <!-- Индикатор сетевой загрузки -->
    <div v-if="loading" class="flex flex-col items-center justify-center gap-3 py-12 text-amber-200/40">
      <div class="h-8 w-8 animate-spin rounded-full border-2 border-amber-500/80 border-t-transparent"></div>
      <span class="text-[11px] font-semibold">Трактирщик тасует карты с сервера FastAPI...</span>
    </div>

    <!-- Интерактивная дорожка курса (Learning Path / Roadmap) -->
    <div v-else class="relative mx-auto flex w-full max-w-4xl flex-col gap-3">
      <!-- Декоративная направляющая линия пути -->
      <div class="pointer-events-none absolute bottom-8 left-[27px] top-8 hidden w-[2px] bg-gradient-to-b from-amber-400/70 via-amber-700/40 to-transparent sm:block">
        <span class="absolute inset-0 blur-[3px] bg-gradient-to-b from-amber-300/40 via-transparent to-transparent"></span>
      </div>

      <!-- Список узлов дорожки тем -->
      <div
        v-for="(node, index) in nodes"
        :key="node.id"
        class="relative z-10 w-full"
      >
        <RoadmapNode
          :node="node"
          :index="index"
          @click-node="handleNodeClick"
        />
      </div>
    </div>

    <!-- Модальное окно предупреждения о заблокированном уроке -->
    <LockedModal
      :is-open="showLockedModal"
      :lesson="lockedLesson"
      @close="closeLockedModal"
    />

    <!-- Модальное окно запуска доступного урока.
         Teleport в body: внутри панели есть backdrop-filter, который ломает
         position: fixed, поэтому окно должно жить на уровне документа. -->
    <Teleport to="body">
      <transition name="modal-fade">
        <div
          v-if="activeSessionLesson"
          class="fixed inset-0 z-[320] flex items-center justify-center overflow-y-auto bg-black/80 p-4 backdrop-blur-sm"
          @click.self="activeSessionLesson = null"
        >
          <div class="relative my-auto w-full max-w-md animate-scale-up overflow-hidden rounded-2xl border border-amber-700/60 bg-[linear-gradient(180deg,#2c1a0d_0%,#1a0e06_55%,#0f0703_100%)] p-5 text-amber-50 shadow-[0_30px_80px_rgba(0,0,0,.9),inset_0_1px_0_rgba(255,255,255,.07)] sm:p-7">
            <span class="pointer-events-none absolute inset-1 rounded-xl border border-amber-500/15" aria-hidden="true"></span>

            <!-- Закрыть -->
            <button
              type="button"
              class="absolute right-3 top-3 flex h-8 w-8 items-center justify-center rounded-full border border-amber-600/40 bg-black/40 text-xs text-amber-200/70 transition hover:border-amber-400/70 hover:text-amber-100 active:scale-95"
              aria-label="Закрыть окно"
              @click="activeSessionLesson = null"
            >
              ✕
            </button>

            <div class="flex items-center gap-3.5 pr-6">
              <div class="flex h-12 w-12 shrink-0 animate-glow-pulse items-center justify-center rounded-full border-2 border-amber-200/70 bg-[radial-gradient(circle_at_35%_30%,#fcd34d,#b45309_78%)] text-2xl text-amber-950 shadow-[0_0_22px_rgba(245,158,11,.5)]">
                ⚔️
              </div>
              <div class="min-w-0">
                <span class="block text-[9px] font-black uppercase tracking-[0.2em] text-amber-500">
                  Карта готова к розыгрышу
                </span>
                <h3 class="mt-0.5 font-['Cinzel',serif] text-lg font-black leading-snug text-amber-100 [overflow-wrap:anywhere]">
                  {{ activeSessionLesson.title }}
                </h3>
              </div>
            </div>

            <p class="mt-4 text-[12px] leading-relaxed text-amber-100/55 sm:text-sm">
              {{ activeSessionLesson.description }}
            </p>

            <div class="mt-5 grid grid-cols-2 gap-2 rounded-xl border border-amber-700/30 bg-black/25 p-3 text-[11px]">
              <div>
                <span class="block text-[9px] uppercase tracking-wider text-amber-100/35">Формат этапа</span>
                <span class="font-bold text-amber-200">
                  {{
                    activeSessionLesson.node_type === 'boss_node'
                      ? '⚔️ Босс-файт (3 раунда)'
                      : activeSessionLesson.node_type === 'comic_node'
                        ? '📖 Сюжетный комикс'
                        : `${activeSessionLesson.questions_count || 9} заданий (6 типов)`
                  }}
                </span>
              </div>
              <div>
                <span class="block text-[9px] uppercase tracking-wider text-amber-100/35">Награда опыта</span>
                <span class="font-bold text-emerald-300">+{{ activeSessionLesson.xp_reward || activeSessionLesson.xp || 100 }} XP</span>
              </div>
            </div>

            <p
              v-if="!isPlayable"
              class="mt-4 rounded-xl border border-amber-500/25 bg-amber-950/35 px-3 py-2 text-[11px] leading-relaxed text-amber-200/60"
            >
              Это особый этап колоды. Его игровая механика будет открыта вместе с босс-файлами и комиксами.
            </p>

            <div class="mt-6 flex items-center justify-end gap-2.5">
              <button
                type="button"
                class="tavern-btn-ghost min-h-[40px] px-4 text-[11px]"
                @click="activeSessionLesson = null"
              >
                Отмена
              </button>
              <button
                type="button"
                class="tavern-btn-gold min-h-[40px] flex-1 px-5 text-[11px] disabled:cursor-not-allowed disabled:opacity-50"
                :disabled="!isPlayable"
                @click="startSession"
              >
                {{ isPlayable ? 'В бой! Начать упражнения' : 'Этап готовится к открытию' }}
              </button>
            </div>
          </div>
        </div>
      </transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import RoadmapNode from './RoadmapNode.vue'
import LockedModal from './LockedModal.vue'

const props = defineProps({
  nodes: { type: Array, required: true },
  levelMeta: { type: Object, required: true },
  completedCount: { type: Number, default: 0 },
  totalCount: { type: Number, default: 0 },
  progressPercent: { type: Number, default: 0 },
  earnedXp: { type: Number, default: 0 },
  loading: { type: Boolean, default: false }
})

const emit = defineEmits(['start-lesson'])

const showLockedModal = ref(false)
const lockedLesson = ref(null)
const activeSessionLesson = ref(null)

const isPlayable = computed(() => {
  const type = activeSessionLesson.value?.node_type
  return !type || ['lesson', 'comic_node', 'boss_node'].includes(type)
})

function handleNodeClick(node) {
  if (node.status === 'locked') {
    lockedLesson.value = node
    showLockedModal.value = true
  } else {
    activeSessionLesson.value = node
  }
}

function closeLockedModal() {
  showLockedModal.value = false
  lockedLesson.value = null
}

function startSession() {
  if (!activeSessionLesson.value || !isPlayable.value) return
  const lesson = activeSessionLesson.value
  activeSessionLesson.value = null
  emit('start-lesson', lesson)
}

// Esc закрывает окно подтверждения — привычный и быстрый способ отказаться
function handleEscape(event) {
  if (event.key === 'Escape' && activeSessionLesson.value) {
    activeSessionLesson.value = null
  }
}

onMounted(() => window.addEventListener('keydown', handleEscape))
onUnmounted(() => window.removeEventListener('keydown', handleEscape))
</script>

<style scoped>
.level-ledger::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 12% 0%, rgba(251, 191, 36, 0.1), transparent 45%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.015) 0px,
      rgba(255, 255, 255, 0.015) 1px,
      transparent 1px,
      transparent 4px
    );
  pointer-events: none;
}

.level-ledger::after {
  content: '';
  position: absolute;
  inset: 3px;
  border-radius: calc(1rem - 3px);
  border: 1px solid rgba(245, 158, 11, 0.1);
  pointer-events: none;
}

.level-crest {
  position: relative;
  display: flex;
  height: 52px;
  width: 52px;
  flex-shrink: 0;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 0.9rem;
  border: 1px solid rgba(251, 191, 36, 0.5);
  background: linear-gradient(180deg, rgba(120, 53, 15, 0.55), rgba(28, 15, 7, 0.9));
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.15), 0 6px 14px rgba(0, 0, 0, 0.55);
}

.level-crest-icon {
  font-size: 20px;
  line-height: 1;
}

.level-crest-code {
  font-family: 'Cinzel', serif;
  font-size: 8px;
  font-weight: 900;
  letter-spacing: 0.16em;
  color: rgba(253, 230, 138, 0.7);
}

.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

@keyframes scaleUp {
  0% {
    opacity: 0;
    transform: scale(0.95) translateY(8px);
  }
  100% {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

.animate-scale-up {
  animation: scaleUp 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}

@keyframes glowPulse {
  0%, 100% { box-shadow: 0 0 18px rgba(245, 158, 11, 0.4); }
  50% { box-shadow: 0 0 30px rgba(245, 158, 11, 0.75); }
}

.animate-glow-pulse {
  animation: glowPulse 2.4s ease-in-out infinite;
}

@media (prefers-reduced-motion: reduce) {
  .animate-glow-pulse,
  .animate-scale-up {
    animation: none;
  }
}
</style>
