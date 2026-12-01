<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\english-platform\frontend\src\components\tavern\LevelDeck.vue -->
  <div class="level-deck relative w-full min-w-0">
    <div class="mb-1.5 flex items-center justify-between gap-2 px-1">
      <span class="flex items-center gap-1.5 font-['Cinzel',serif] text-[8px] font-black uppercase tracking-[0.22em] text-amber-300/75 sm:text-[9px]">
        <span class="tavern-rune-dot"></span>
        Каталог уровней
      </span>
      <span class="hidden text-[8px] font-bold uppercase tracking-[0.16em] text-amber-200/35 sm:inline">
        CEFR · {{ levels.length }} колод
      </span>
    </div>

    <!-- Карты разложены на стойке; на узких экранах — аккуратный свайп -->
    <div
      ref="rowRef"
      class="level-deck-row scrollbar-none -mx-1 flex snap-x snap-mandatory items-end gap-2 overflow-x-auto overflow-y-hidden px-1 pb-3 pt-4 sm:gap-2.5"
    >
      <LevelCard
        v-for="(lvl, index) in levels"
        :key="lvl.id"
        :level="lvl"
        :index="index"
        :active="activeLevel === lvl.id"
        @select="$emit('select-level', $event)"
      />
    </div>

    <!-- Тонкая подсказка о свайпе, пока колода не помещается целиком -->
    <p class="mt-0.5 text-center text-[8px] font-semibold uppercase tracking-[0.14em] text-amber-200/30 lg:hidden">
      смахните колоду →
    </p>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref, watch } from 'vue'
import LevelCard from './LevelCard.vue'

const props = defineProps({
  levels: { type: Array, required: true },
  activeLevel: { type: String, required: true }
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

/* safe center: если колода не помещается, она прижимается к началу,
   иначе центрирование обрезает первую карту и до неё нельзя доскроллить */
@media (min-width: 768px) {
  .level-deck-row {
    justify-content: safe center;
  }

  /* На десктопе показываем тонкий скроллбар, если колода всё же не влезла */
  .level-deck-row.scrollbar-none {
    scrollbar-width: thin;
    scrollbar-color: rgba(245, 158, 11, 0.55) transparent;
  }

  .level-deck-row.scrollbar-none::-webkit-scrollbar {
    display: block;
    height: 4px;
  }

  .level-deck-row.scrollbar-none::-webkit-scrollbar-thumb {
    background: rgba(245, 158, 11, 0.55);
    border-radius: 999px;
  }
}
</style>
