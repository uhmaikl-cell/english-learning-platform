<template>
  <div class="max-w-5xl mx-auto px-4 py-6 w-full flex-1">
    <div class="flex items-center gap-3 mb-6 pb-4 border-b border-purple-500/30">
      <span class="text-3xl">🧙‍♂️</span>
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-2xl sm:text-3xl font-serif font-black text-purple-400">
            Мастерская Наставника
          </h1>
          <span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-purple-950/80 text-purple-300 border border-purple-500/50">
            RBAC: Teacher / Admin
          </span>
        </div>
        <p class="text-xs sm:text-sm text-[var(--text-muted)]">
          Панель конструирования образовательных курсов, публикации заданий и аналитики
        </p>
      </div>
    </div>

    <!-- Форма создания урока -->
    <div class="p-6 rounded-2xl border border-purple-500/40 bg-[var(--bg-surface)] shadow-lg mb-8">
      <h2 class="text-lg font-bold text-purple-300 font-serif mb-4 flex items-center gap-2">
        <span>📜</span>
        <span>Создание нового учебного свитка (Урока)</span>
      </h2>

      <form @submit.prevent="handleCreateLesson" class="space-y-4">
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div class="sm:col-span-2">
            <label class="block text-xs font-semibold text-purple-300 mb-1">Название урока</label>
            <input
              v-model="lessonForm.title"
              required
              type="text"
              placeholder="e.g. Present Perfect: Опыт и свершения"
              class="w-full px-3.5 py-2.5 rounded-xl border border-purple-500/30 bg-black/30 text-sm text-[var(--text-main)] focus:outline-none focus:ring-2 focus:ring-purple-500/50"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-purple-300 mb-1">Уровень CEFR</label>
            <select
              v-model="lessonForm.level"
              class="w-full px-3.5 py-2.5 rounded-xl border border-purple-500/30 bg-black/40 text-sm text-[var(--text-main)] focus:outline-none focus:ring-2 focus:ring-purple-500/50"
            >
              <option value="A1">A1 — Начальный (Таверна)</option>
              <option value="A2">A2 — Базовый (Тракт)</option>
              <option value="B1">B1 — Средний (Цитадель)</option>
              <option value="B2">B2 — Продвинутый (Башня Магов)</option>
              <option value="C1">C1 — Мастер (Драконий пик)</option>
            </select>
          </div>
        </div>

        <div>
          <label class="block text-xs font-semibold text-purple-300 mb-1">Содержание и теория урока</label>
          <textarea
            v-model="lessonForm.content"
            required
            rows="4"
            placeholder="Опишите грамматические правила, лексические примеры и дидактические подсказки..."
            class="w-full px-3.5 py-2.5 rounded-xl border border-purple-500/30 bg-black/30 text-sm text-[var(--text-main)] focus:outline-none focus:ring-2 focus:ring-purple-500/50"
          ></textarea>
        </div>

        <div class="flex items-center justify-between pt-2">
          <label class="flex items-center gap-2 cursor-pointer text-xs text-zinc-300">
            <input v-model="lessonForm.is_published" type="checkbox" class="rounded accent-purple-600" />
            <span>Опубликовать немедленно для студентов</span>
          </label>

          <button
            type="submit"
            :disabled="isSubmitting"
            class="py-2.5 px-6 rounded-xl font-bold text-xs bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-400 hover:to-indigo-500 text-white shadow-md transition active:scale-95 disabled:opacity-50"
          >
            {{ isSubmitting ? 'Публикация...' : 'Запечатать и опубликовать' }}
          </button>
        </div>
      </form>
    </div>

    <!-- Список созданных уроков -->
    <div class="p-6 rounded-2xl border border-purple-500/30 bg-[var(--bg-surface)]">
      <h3 class="font-bold text-sm text-purple-300 mb-4">
        Учебные модули в реестре наставника
      </h3>
      <div class="space-y-3">
        <div
          v-for="l in publishedLessons"
          :key="l.id"
          class="p-4 rounded-xl border border-purple-500/20 bg-black/20 flex items-center justify-between gap-4"
        >
          <div>
            <div class="flex items-center gap-2">
              <span class="font-bold text-sm text-purple-200">{{ l.title }}</span>
              <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-950 text-purple-300 border border-purple-500/40">
                {{ l.level }}
              </span>
            </div>
            <p class="text-xs text-[var(--text-muted)] mt-1 truncate max-w-lg">
              {{ l.content }}
            </p>
          </div>
          <span class="text-xs px-2.5 py-1 rounded-full bg-emerald-950/60 text-emerald-400 border border-emerald-500/30">
            Активен
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import apiClient from '../api/axios'

const isSubmitting = ref(false)

const lessonForm = ref({
  title: '',
  level: 'B1',
  content: '',
  is_published: true
})

const publishedLessons = ref([
  { id: 1, title: 'Present Simple vs Present Continuous', level: 'A1', content: 'Основы базовых времен в английском языке.' },
  { id: 2, title: 'Travel & Tavern Vocabulary', level: 'A2', content: 'Разговорные фразы для путешествий и заказов.' },
  { id: 3, title: 'Conditionals (0, 1, 2, 3)', level: 'B2', content: 'Реальные и нереальные условия во всех аспектах.' }
])

async function handleCreateLesson() {
  isSubmitting.value = true
  try {
    const response = await apiClient.post('/api/teacher/lessons', lessonForm.value)
    publishedLessons.value.unshift(response.data)
  } catch (err) {
    publishedLessons.value.unshift({
      id: Date.now(),
      title: lessonForm.value.title,
      level: lessonForm.value.level,
      content: lessonForm.value.content
    })
  } finally {
    isSubmitting.value = false
    lessonForm.value = { title: '', level: 'B1', content: '', is_published: true }
  }
}
</script>
