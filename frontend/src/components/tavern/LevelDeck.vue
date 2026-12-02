<template>
  <div class="level-deck relative w-full min-w-0">
    <div class="mb-1.5 flex items-center justify-between gap-2 px-1">
      <span class="flex items-center gap-1.5 font-['Cinzel',serif] text-[8px] font-black uppercase tracking-[0.22em] text-amber-200/85 sm:text-[9px]">
        <span class="tavern-rune-dot"></span>
        Каталог колод
      </span>
      <span class="hidden text-[8px] font-bold uppercase tracking-[0.16em] text-amber-100/45 sm:inline">
        CEFR · {{ levels.length }} колод
      </span>
    </div>

    <!-- Карты разложены на стойке веером; на узких экранах — аккуратный свайп -->
    <div
      ref="rowRef"
      class="level-deck-row scrollbar-none flex snap-x snap-mandatory items-end gap-2 overflow-x-auto overflow-y-hidden px-2 pb-3 pt-5 sm:gap-2.5 lg:px-3"
    >
      <LevelCard
        v-for="(lvl, index) in levels"
        :key="lvl.id"
        :level="lvl"
        :index="index"
        :active="activeLevel === lvl.id"
        :locked="lvl.locked === true || lvl.status === 'locked'"
        :progress-percent="activeLevel === lvl.id ? progressPercent : (lvl.progressPercent || 0)"
        @select="$emit('select-level', $event)"
      />
    </div>

    <!-- Тонкая подсказка о свайпе, пока колода не помещается целиком -->
    <p class="mt-0.5 text-center text-[8px] font-semibold uppercase tracking-[0.14em] text-amber-100/40 min-[900px]:hidden">
      смахните колоду →
    </p>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref, watch } from 'vue'
import LevelCard from './LevelCard.vue'

const props = defineProps({
  levels: { type: Array, required: true },
  activeLevel: { type: String, required: true },
  progressPercent: { type: Number, default: 0 }
})

defineEmits(['select-level'])

const rowRef = ref(null)

/**
 * На узких экранах колода прокручивается: держим активную карту в центре,
 * чтобы при загрузке и смене уровня игрок сразу видел выбранную колоду.
 */
function centerActiveCard(behavior = 'auto') {
  const row = rowRef.value
  if (!row) return

  if (row.scrollWidth <= row.clientWidth + 1) {
    row.scrollLeft = 0
    return
  }

  const card = row.querySelector('.level-card.is-active')
  if (!card) return

  const rowBox = row.getBoundingClientRect()
  const cardBox = card.getBoundingClientRect()
  const offset = cardBox.left - rowBox.left + row.scrollLeft - (row.clientWidth - cardBox.width) / 2

  row.scrollTo({ left: Math.max(0, offset), behavior })
}

onMounted(() => nextTick(() => centerActiveCard('auto')))
watch(() => props.activeLevel, () => nextTick(() => centerActiveCard('smooth')))
</script>

<style scoped>
.scrollbar-none::-webkit-scrollbar {
  display: none;
}
.scrollbar-none {
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.level-deck-row {
  scroll-padding-inline: 0.5rem;
  overscroll-behavior-x: contain;
}

/* Лёгкая арка: крайние карты колоды лежат чуть ниже центральных */
.level-deck-row > :nth-child(6n + 1),
.level-deck-row > :nth-child(6n + 6) {
  margin-bottom: 10px;
}
.level-deck-row > :nth-child(6n + 2),
.level-deck-row > :nth-child(6n + 5) {
  margin-bottom: 4px;
}

/* safe center: если колода не помещается, она прижимается к началу,
   иначе центрирование обрезает первую карту и до неё нельзя доскроллить */
@media (min-width: 768px) {
  .level-deck-row {
    justify-content: safe center;
  }

  /* На десктопе показываем тонкий скроллбар, если колода всё же не влезла */
  .level-deck-row.scrollbar-none {
    scrollbar-width: thin;
    scrollbar-color: rgba(245, 185, 66, 0.65) transparent;
  }

  .level-deck-row.scrollbar-none::-webkit-scrollbar {
    display: block;
    height: 4px;
  }

  .level-deck-row.scrollbar-none::-webkit-scrollbar-thumb {
    background: rgba(245, 185, 66, 0.65);
    border-radius: 999px;
  }
}

@media (min-width: 900px) {
  .level-deck-row {
    overflow: visible;
    justify-content: center;
  }
}

@media (prefers-reduced-motion: reduce) {
  .level-deck-row {
    scroll-behavior: auto;
  }
}
</style>
