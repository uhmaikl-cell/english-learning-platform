<template>
  <div
    class="tarot-node group relative w-full overflow-hidden rounded-2xl border transition-all duration-300"
    :class="cardClass"
  >
    <!-- Декоративные угловые флероны -->
    <span class="node-fleuron left-1.5 top-1">❧</span>
    <span class="node-fleuron right-1.5 top-1 rotate-90">❧</span>
    <span class="node-fleuron bottom-1 left-1.5 -rotate-90">❧</span>
    <span class="node-fleuron bottom-1 right-1.5 rotate-180">❧</span>

    <div class="relative z-10 flex flex-col gap-3 p-3.5 sm:flex-row sm:items-center sm:gap-4 sm:p-4">
      <!-- Медальон с римской цифрой и печатью -->
      <div class="flex items-center gap-3 sm:gap-3.5">
        <div class="node-medallion" :class="medallionClass">
          <span class="node-roman">{{ romanNumeral }}</span>
          <span class="node-sigil">{{ nodeIcon }}</span>
        </div>

        <div class="flex min-w-0 flex-col sm:hidden">
          <span class="node-badge" :class="badgeClass">{{ stageLabel }}</span>
          <h3 class="mt-1 truncate font-['Cinzel',serif] text-sm font-black" :class="titleClass">
            {{ node.title }}
          </h3>
        </div>
      </div>

      <!-- Заголовок и описание -->
      <div class="flex min-w-0 flex-1 flex-col">
        <div class="mb-1 hidden flex-wrap items-center gap-2 sm:flex">
          <span class="node-badge" :class="badgeClass">{{ stageLabel }}</span>

          <span v-if="node.node_type === 'boss_node'" class="node-badge border-red-500/40 bg-red-950/70 text-red-300">
            👹 Финальный босс
          </span>
          <span v-else-if="node.node_type === 'comic_node'" class="node-badge border-purple-500/40 bg-purple-950/70 text-purple-300">
            📖 История и грамматика
          </span>

          <span v-if="isCurrentActive" class="node-badge animate-pulse border-amber-300/60 bg-amber-400 text-amber-950">
            ● Текущая карта
          </span>
          <span v-else-if="isCompleted" class="node-badge border-emerald-500/40 bg-emerald-950/70 text-emerald-300">
            ✓ Запечатано
          </span>
        </div>

        <h3 class="hidden truncate font-['Cinzel',serif] text-[15px] font-black sm:block" :class="titleClass">
          {{ node.title }}
        </h3>

        <p class="mt-1 line-clamp-2 text-[11px] leading-relaxed text-[var(--text-muted)] sm:text-[12px]">
          {{ node.description }}
        </p>
      </div>

      <!-- Награда и действие -->
      <div class="flex w-full items-center justify-between gap-3 border-t border-amber-700/15 pt-2.5 sm:w-auto sm:justify-end sm:border-t-0 sm:pt-0">
        <div class="flex flex-col text-left sm:text-right">
          <span class="flex items-center gap-1 text-[11px] font-black text-amber-400 sm:justify-end">
            <span>⚡</span>
            <span>+{{ node.xp || 100 }} XP</span>
          </span>
          <span v-if="isCompleted" class="text-[9px] font-semibold text-emerald-400">Пройдено · 0.5× XP</span>
          <span v-else-if="node.status === 'locked'" class="text-[9px] text-amber-100/30">Заблокировано</span>
          <span v-else class="text-[9px] font-semibold text-amber-400/80">Доступно</span>
        </div>

        <button
          type="button"
          class="node-action active:scale-95"
          :class="actionClass"
          @click="$emit('click-node', node)"
        >
          <span v-if="node.status === 'locked'">🔒 Закрыто</span>
          <span v-else-if="isCompleted">↻ Повторить</span>
          <span v-else>⚔️ Начать</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  node: {
    type: Object,
    required: true
  },
  index: {
    type: Number,
    required: true
  }
})

defineEmits(['click-node'])

const isCompleted = computed(() => props.node.status === 'completed')
const isCurrentActive = computed(() => props.node.status === 'unlocked')

const ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX']
const romanNumeral = computed(() => ROMAN[props.index] || String(props.index + 1))

const stageLabel = computed(() => `Этап ${props.index + 1}`)

const nodeIcon = computed(() => {
  if (props.node.status === 'locked') return '🔒'
  if (props.node.node_type === 'boss_node') return '👹'
  if (props.node.node_type === 'comic_node') return '📖'
  if (isCompleted.value) return '✨'
  return '⚔️'
})

const cardClass = computed(() => {
  if (isCompleted.value) {
    return 'border-emerald-600/50 bg-[linear-gradient(180deg,rgba(10,45,34,.55),rgba(6,20,15,.8))] hover:border-emerald-400/70'
  }
  if (isCurrentActive.value) {
    return 'is-active border-amber-300/80 bg-[linear-gradient(180deg,rgba(66,37,13,.82),rgba(28,15,7,.92))] shadow-[0_18px_40px_-20px_rgba(0,0,0,.95),0_0_30px_-12px_rgba(245,158,11,.55)] ring-2 ring-amber-400/20'
  }
  return 'border-amber-900/50 bg-[linear-gradient(180deg,rgba(24,14,8,.8),rgba(12,7,3,.86))] opacity-70 hover:opacity-90'
})

const medallionClass = computed(() => {
  if (isCompleted.value) {
    return 'border-emerald-400/60 bg-[radial-gradient(circle_at_35%_30%,#065f46,#022c22_75%)] text-emerald-200'
  }
  if (isCurrentActive.value) {
    return 'border-amber-200/80 bg-[radial-gradient(circle_at_35%_30%,#fcd34d,#b45309_78%)] text-amber-950 shadow-[0_0_22px_rgba(245,158,11,.5)]'
  }
  return 'border-amber-800/60 bg-[radial-gradient(circle_at_35%_30%,#3b2413,#140a04_80%)] text-amber-200/45'
})

const badgeClass = computed(() => {
  if (isCompleted.value) return 'border-emerald-500/40 bg-emerald-950/70 text-emerald-300'
  if (isCurrentActive.value) return 'border-amber-400/60 bg-amber-950/80 text-amber-300'
  return 'border-amber-800/50 bg-black/40 text-amber-100/35'
})

const titleClass = computed(() => {
  if (isCompleted.value) return 'text-emerald-200'
  if (isCurrentActive.value) return 'text-amber-100'
  return 'text-amber-100/45'
})

const actionClass = computed(() => {
  if (isCompleted.value) return 'border-emerald-500/40 bg-emerald-900/55 text-emerald-200 hover:bg-emerald-800/70'
  if (isCurrentActive.value) return 'border-amber-200/70 bg-[linear-gradient(180deg,#fcd34d,#f59e0b_60%,#b45309)] text-amber-950 shadow-[0_10px_22px_-10px_rgba(245,158,11,.8),inset_0_1px_0_rgba(255,255,255,.5)] hover:brightness-105'
  return 'border-amber-800/50 bg-zinc-900/70 text-amber-100/40 hover:bg-zinc-800/80'
})
</script>

<style scoped>
.tarot-node::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 18% 0%, rgba(255, 255, 255, 0.055), transparent 40%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.018) 0px,
      rgba(255, 255, 255, 0.018) 1px,
      transparent 1px,
      transparent 4px
    );
  pointer-events: none;
}

.tarot-node::after {
  content: '';
  position: absolute;
  inset: 3px;
  border-radius: calc(1rem - 3px);
  border: 1px solid rgba(245, 158, 11, 0.1);
  pointer-events: none;
}

.tarot-node.is-active::before {
  background:
    radial-gradient(circle at 50% 0%, rgba(251, 191, 36, 0.14), transparent 55%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.02) 0px,
      rgba(255, 255, 255, 0.02) 1px,
      transparent 1px,
      transparent 4px
    );
}

.node-fleuron {
  position: absolute;
  z-index: 2;
  font-size: 11px;
  line-height: 1;
  color: rgba(245, 158, 11, 0.28);
  pointer-events: none;
}

.is-active .node-fleuron {
  color: rgba(251, 191, 36, 0.65);
}

.node-medallion {
  position: relative;
  display: flex;
  height: 52px;
  width: 52px;
  flex-shrink: 0;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1px;
  border-radius: 999px;
  border: 2px solid;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.18), 0 6px 14px rgba(0, 0, 0, 0.6);
  transition: transform 0.25s ease;
}

.tarot-node:hover .node-medallion {
  transform: translateY(-1px) scale(1.03);
}

.node-roman {
  font-family: 'Cinzel', serif;
  font-size: 8px;
  font-weight: 900;
  letter-spacing: 0.1em;
  opacity: 0.65;
  line-height: 1;
}

.node-sigil {
  font-size: 17px;
  line-height: 1.1;
}

.node-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  border-radius: 999px;
  border: 1px solid;
  padding: 1px 7px;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  white-space: nowrap;
}

.node-action {
  min-height: 36px;
  border-radius: 0.7rem;
  border: 1px solid;
  padding: 0 0.85rem;
  font-size: 11px;
  font-weight: 800;
  transition: transform 0.16s ease, background 0.16s ease, filter 0.16s ease;
  white-space: nowrap;
}
</style>
