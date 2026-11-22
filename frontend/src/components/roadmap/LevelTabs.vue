<template>
  <div class="w-full flex flex-col gap-2">
    <!-- Заголовок секции каталога -->
    <div class="flex items-center justify-between px-1 text-[var(--text-muted)]">
      <span class="level-section-label flex items-center gap-2 font-['Cinzel',serif] text-[9px] font-black uppercase tracking-[0.2em] text-amber-300/80 sm:text-[10px]">
        <span class="tavern-rune-dot"></span>
        <span>Каталог уровней</span>
      </span>
      <span class="level-section-meta hidden text-[9px] font-bold uppercase tracking-[0.16em] text-amber-500/60 sm:inline">
        CEFR · A1–C1
      </span>
    </div>

    <!-- Адаптивная полоса переключения уровней с поддержкой touch-скролла -->
    <div class="scrollbar-none flex w-full items-stretch gap-2 overflow-x-auto pb-2 pt-1 select-none sm:gap-2.5">
      <button
        v-for="lvl in levels"
        :key="lvl.id"
        type="button"
        class="level-signboard group relative flex flex-shrink-0 items-center gap-2.5 rounded-2xl border px-3 py-2.5 transition-all duration-300 sm:px-4"
        :class="[
          activeLevel === lvl.id
            ? 'is-active border-amber-300/80 bg-[linear-gradient(180deg,#fcd34d_0%,#f59e0b_52%,#b45309_100%)] text-amber-950 shadow-[0_14px_30px_-12px_rgba(245,158,11,.7),inset_0_1px_0_rgba(255,255,255,.6)] sm:-translate-y-0.5'
            : 'border-amber-800/60 bg-[linear-gradient(180deg,rgba(40,24,13,.88),rgba(16,9,5,.94))] text-amber-100/80 hover:-translate-y-0.5 hover:border-amber-400/70 hover:text-amber-100'
        ]"
        :aria-pressed="activeLevel === lvl.id"
        @click="$emit('select-level', lvl.id)"
      >
        <!-- Угловые заклёпки -->
        <span class="sign-rivet left-1 top-1"></span>
        <span class="sign-rivet right-1 top-1"></span>
        <span class="sign-rivet bottom-1 left-1"></span>
        <span class="sign-rivet bottom-1 right-1"></span>

        <!-- Иконка уровня -->
        <span
          class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border text-base transition-transform duration-300 group-hover:scale-110"
          :class="activeLevel === lvl.id
            ? 'border-amber-900/40 bg-amber-950/15'
            : 'border-amber-700/50 bg-amber-950/60 text-amber-300'"
        >
          {{ lvl.icon }}
        </span>

        <!-- Текстовое описание уровня -->
        <div class="flex flex-col text-left">
          <span class="flex items-baseline gap-1.5">
            <span class="font-['Cinzel',serif] text-sm font-black leading-none tracking-wide">{{ lvl.code }}</span>
            <span class="hidden text-[10px] font-medium opacity-75 md:inline">· {{ lvl.name }}</span>
          </span>
          <span
            class="mt-1 text-[9px] font-bold uppercase tracking-[0.14em]"
            :class="activeLevel === lvl.id ? 'text-amber-900/80' : 'text-[var(--text-muted)]'"
          >
            {{ lvl.name }} · {{ lvl.badge }}
          </span>
        </div>

        <!-- Индикатор активного состояния -->
        <span
          v-if="activeLevel === lvl.id"
          class="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full bg-amber-100 shadow-[0_0_10px_rgba(255,255,255,.9)]"
        ></span>
      </button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  levels: {
    type: Array,
    required: true
  },
  activeLevel: {
    type: String,
    required: true
  }
})

defineEmits(['select-level'])
</script>

<style scoped>
/* Скрытие стандартного скроллбара для чистой мобильной верстки */
.scrollbar-none::-webkit-scrollbar {
  display: none;
}
.scrollbar-none {
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.level-signboard::after {
  content: '';
  position: absolute;
  inset: 3px;
  border-radius: 0.8rem;
  border: 1px solid rgba(245, 158, 11, 0.14);
  pointer-events: none;
}

.level-signboard.is-active::after {
  border-color: rgba(120, 53, 15, 0.25);
}

.sign-rivet {
  position: absolute;
  height: 4px;
  width: 4px;
  border-radius: 999px;
  background: radial-gradient(circle at 35% 35%, #fef08a, #b45309 65%, #451a03);
  box-shadow: 0 1px 1px rgba(0, 0, 0, 0.8);
  opacity: 0.8;
}

.level-signboard.is-active .sign-rivet {
  background: radial-gradient(circle at 35% 35%, #fffbeb, #92400e 70%);
}
</style>
