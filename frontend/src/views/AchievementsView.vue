<template>
  <div class="max-w-5xl mx-auto px-4 py-6 w-full flex-1">
    <div class="flex items-center gap-3 mb-6 pb-4 border-b border-amber-600/30">
      <span class="text-3xl">🏆</span>
      <div>
        <h1 class="text-2xl sm:text-3xl font-serif font-black text-amber-500 dark:text-amber-400">
          Зал Достижений и Наград
        </h1>
        <p class="text-xs sm:text-sm text-[var(--text-muted)]">
          Ваши триумфы в освоении английского языка и исследовании Гильдии
        </p>
      </div>
    </div>

    <!-- Статистика достижений -->
    <div class="p-4 rounded-2xl border border-amber-600/30 bg-[var(--bg-surface)] mb-6 flex flex-wrap items-center justify-between gap-4">
      <div>
        <div class="text-xs text-[var(--text-muted)]">Разблокировано наград</div>
        <div class="text-xl font-bold text-amber-400 font-serif">
          {{ unlockedCount }} из {{ achievementsList.length }}
        </div>
      </div>
      <div class="w-full sm:w-64 h-3 rounded-full bg-black/40 border border-amber-600/30 overflow-hidden">
        <div
          class="h-full bg-gradient-to-r from-amber-500 to-amber-300 transition-all duration-500"
          :style="{ width: `${(unlockedCount / achievementsList.length) * 100}%` }"
        ></div>
      </div>
    </div>

    <!-- Сетка достижений -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="ach in achievementsList"
        :key="ach.id"
        class="p-4 rounded-2xl border transition-all duration-300 flex items-start gap-3.5 relative overflow-hidden"
        :class="ach.unlocked ? 'border-amber-500/50 bg-[var(--bg-surface)] shadow-md' : 'border-zinc-800 bg-black/30 opacity-60'"
      >
        <div
          class="w-12 h-12 rounded-xl flex items-center justify-center text-2xl border flex-shrink-0"
          :class="ach.unlocked ? 'bg-amber-950/40 border-amber-500/60 shadow-inner' : 'bg-zinc-900 border-zinc-700'"
        >
          {{ ach.icon }}
        </div>

        <div class="flex-1 min-w-0">
          <div class="flex items-center justify-between gap-2">
            <h3 class="font-bold text-sm truncate" :class="ach.unlocked ? 'text-amber-300' : 'text-zinc-400'">
              {{ ach.title }}
            </h3>
            <span v-if="ach.unlocked" class="text-xs text-amber-400 font-bold">✓</span>
          </div>
          <p class="text-xs text-[var(--text-muted)] mt-1 line-clamp-2">
            {{ ach.description }}
          </p>
          <div class="mt-2 text-[10px] font-semibold text-amber-500/80">
            Награда: +{{ ach.xp }} XP
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const achievementsList = ref([
  { id: 1, title: 'Первые шаги', description: 'Успешно завершите свой первый урок', icon: '👣', xp: 50, unlocked: true },
  { id: 2, title: 'Снайпер', description: 'Пройдите урок без единой ошибки', icon: '🎯', xp: 75, unlocked: true },
  { id: 3, title: 'Ударник (3 дня)', description: 'Удерживайте серию ежедневных занятий 3 дня', icon: '🔥', xp: 100, unlocked: true },
  { id: 4, title: 'Эрудит (100 XP)', description: 'Накопите суммарно более 100 очков опыта', icon: '🧠', xp: 100, unlocked: true },
  { id: 5, title: 'Победитель Гоблина', description: 'Одержите верх в финальном босс-файте уровня A1', icon: '⚔️', xp: 150, unlocked: false },
  { id: 6, title: 'Мастер Лексики', description: 'Добавьте не менее 20 слов в личный словарь', icon: '📚', xp: 120, unlocked: false }
])

const unlockedCount = computed(() => achievementsList.value.filter(a => a.unlocked).length)
</script>
