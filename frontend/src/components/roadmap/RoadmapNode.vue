<template>
  <GameCard
    :rarity="cardRarity"
    :active="isCurrentActive"
    :locked="node.status === 'locked'"
  >
    <div class="relative z-10 flex h-full min-h-[112px] flex-col justify-between gap-3 p-4 sm:flex-row sm:items-center sm:gap-4 sm:p-5">
      <!-- Медальон с римской цифрой и печатью -->
      <div class="flex items-center gap-3 sm:gap-3.5">
        <div class="node-medallion" :class="medallionClass">
          <span class="node-roman">{{ romanNumeral }}</span>
          <span class="node-sigil">{{ nodeIcon }}</span>
        </div>

        <div class="flex min-w-0 flex-col sm:hidden">
          <span class="node-badge w-fit" :class="badgeClass">{{ stageLabel }}</span>
          <h3 class="mt-1 line-clamp-2 font-['Cinzel',serif] text-sm font-black leading-snug" :class="titleClass">
            {{ node.title }}
          </h3>
        </div>
      </div>

      <!-- Заголовок и описание -->
      <div class="flex min-w-0 flex-1 flex-col">
        <div class="mb-1 hidden flex-wrap items-center gap-2 sm:flex">
          <span class="node-badge" :class="badgeClass">{{ stageLabel }}</span>

          <span v-if="node.node_type === 'boss_node'" class="node-badge border-red-400/50 bg-red-950/70 text-red-200">
            👹 Финальный босс
          </span>
          <span v-else-if="node.node_type === 'comic_node'" class="node-badge border-sky-400/50 bg-sky-950/70 text-sky-200">
            📖 История и грамматика
          </span>

          <span v-if="isCurrentActive" class="node-badge border-amber-200/70 bg-[linear-gradient(180deg,#ffd970,#f5b942)] text-amber-950 shadow-[0_0_14px_rgba(255,217,112,.65)]">
            ● Текущая карта
          </span>
          <span v-else-if="isCompleted" class="node-badge border-emerald-400/50 bg-emerald-900/70 text-emerald-200">
            ✓ Запечатано
          </span>
        </div>

        <h3 class="hidden line-clamp-2 font-['Cinzel',serif] text-[15px] font-black leading-snug sm:block" :class="titleClass">
          {{ node.title }}
        </h3>

        <p class="mt-1 line-clamp-2 text-[11px] leading-relaxed text-amber-100/65 sm:text-[12px]">
          {{ node.description }}
        </p>
      </div>

      <!-- Награда и действие -->
      <div class="flex w-full items-center justify-between gap-3 border-t border-amber-500/20 pt-2.5 sm:w-auto sm:justify-end sm:border-t-0 sm:pt-0">
        <div class="flex flex-col items-start gap-1 sm:items-end">
          <span class="node-xp">
            <span aria-hidden="true">✦</span>
            <span>+{{ node.xp || node.xp_reward || 100 }} XP</span>
          </span>
          <span v-if="isCompleted" class="text-[9px] font-semibold text-emerald-300/80">Пройдено · 0.5× XP</span>
          <span v-else-if="node.status === 'locked'" class="text-[9px] text-amber-100/35">Запечатано</span>
          <span v-else class="text-[9px] font-semibold text-amber-300/85">Доступно</span>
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
  </GameCard>
</template>

<script setup>
import { computed } from 'vue'
import GameCard from '../GameCard.vue'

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

/** Редкость рамки урока: босс — эпик, история — редкая, текущая — легендарная. */
const cardRarity = computed(() => {
  if (props.node.status === 'locked') return 'locked'
  if (isCompleted.value) return 'uncommon'
  if (props.node.node_type === 'boss_node') return 'epic'
  if (props.node.node_type === 'comic_node') return 'rare'
  if (isCurrentActive.value) return 'legendary'
  return 'common'
})

const medallionClass = computed(() => {
  if (isCompleted.value) {
    return 'border-emerald-300/70 bg-[radial-gradient(circle_at_35%_30%,#6ee7b7,#047857_55%,#022c22_100%)] text-emerald-50 shadow-[0_0_20px_rgba(52,211,153,.45)]'
  }
  if (isCurrentActive.value) {
    return 'border-amber-100/90 bg-[radial-gradient(circle_at_35%_30%,#fff3c4,#f5b942_45%,#b45309_100%)] text-amber-950 shadow-[0_0_24px_rgba(255,191,36,.7)]'
  }
  return 'border-amber-200/35 bg-[radial-gradient(circle_at_35%_30%,#6b3a1a,#2a1406_80%)] text-amber-100/45'
})

const badgeClass = computed(() => {
  if (isCompleted.value) return 'border-emerald-400/40 bg-emerald-950/60 text-emerald-200'
  if (isCurrentActive.value) return 'border-amber-300/60 bg-amber-950/70 text-amber-200'
  return 'border-amber-500/35 bg-black/35 text-amber-100/50'
})

const titleClass = computed(() => {
  if (isCompleted.value) return 'text-emerald-100'
  if (isCurrentActive.value) return 'text-amber-50'
  return 'text-amber-50/80'
})

const actionClass = computed(() => {
  if (isCompleted.value) {
    return 'border-emerald-300/55 bg-[linear-gradient(180deg,#34d399,#059669_65%,#065f46)] text-emerald-950 shadow-[0_8px_18px_-8px_rgba(16,185,129,.7),inset_0_1px_0_rgba(255,255,255,.5)] hover:brightness-105'
  }
  if (isCurrentActive.value) {
    return 'border-amber-100/80 bg-[linear-gradient(180deg,#ffe9a8,#ffd970_35%,#f5b942_70%,#c2690b)] text-amber-950 shadow-[0_10px_22px_-10px_rgba(245,158,11,.9),inset_0_1px_0_rgba(255,255,255,.65)] hover:brightness-105'
  }
  return 'border-amber-600/45 bg-amber-950/55 text-amber-100/45 hover:bg-amber-900/60'
})
</script>

<style scoped>
.node-medallion {
  position: relative;
  display: flex;
  height: 54px;
  width: 54px;
  flex-shrink: 0;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1px;
  border-radius: 999px;
  border: 2px solid;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.28),
    0 6px 14px rgba(0, 0, 0, 0.6);
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.node-medallion::after {
  content: '';
  position: absolute;
  inset: 4px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.28);
  pointer-events: none;
}

.group:hover .node-medallion {
  transform: translateY(-2px) scale(1.06);
}

.node-roman {
  font-family: 'Cinzel', serif;
  font-size: 8px;
  font-weight: 900;
  letter-spacing: 0.1em;
  opacity: 0.7;
  line-height: 1;
}

.node-sigil {
  font-size: 18px;
  line-height: 1.1;
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.45));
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

.node-xp {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  border-radius: 999px;
  border: 1px solid rgba(255, 214, 160, 0.45);
  background: radial-gradient(circle at 35% 30%, #ffb4a2 0%, #d9382a 55%, #7a150e 100%);
  padding: 2px 8px;
  font-size: 10px;
  font-weight: 900;
  color: #fff8e7;
  box-shadow:
    0 3px 8px rgba(60, 10, 6, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
}

.node-action {
  min-height: 38px;
  border-radius: 0.75rem;
  border: 1px solid;
  padding: 0 0.95rem;
  font-size: 11px;
  font-weight: 900;
  transition: transform 0.16s ease, background 0.16s ease, filter 0.16s ease;
  white-space: nowrap;
}

.node-action:active {
  transform: scale(0.95);
}

@media (prefers-reduced-motion: reduce) {
  .node-medallion,
  .node-action {
    transition: none;
  }
}
</style>
