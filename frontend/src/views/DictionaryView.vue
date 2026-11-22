<template>
  <div class="max-w-5xl mx-auto px-4 py-6 w-full flex-1">
    <!-- Шапка страницы словаря -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6 pb-4 border-b border-amber-600/30">
      <div>
        <div class="flex items-center gap-3">
          <span class="text-3xl">📖</span>
          <div>
            <h1 class="text-2xl sm:text-3xl font-serif font-black text-amber-500 dark:text-amber-400">
              Персональный словарь
            </h1>
            <p class="text-xs sm:text-sm text-[var(--text-muted)]">
              Индивидуальный лексикон: повторение слов по методике интервального запоминания
            </p>
          </div>
        </div>
      </div>

      <button
        type="button"
        class="py-2.5 px-4 rounded-xl font-bold text-xs sm:text-sm bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-400 hover:to-amber-500 text-amber-950 shadow flex items-center justify-center gap-2 transition active:scale-95"
        @click="showAddModal = true"
      >
        <span>➕</span>
        <span>Добавить слово</span>
      </button>
    </div>

    <!-- Поиск и фильтры -->
    <div class="mb-6 flex flex-col sm:flex-row gap-3">
      <div class="relative flex-1">
        <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-amber-500/70">
          🔍
        </span>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Поиск по слову, переводу или контексту..."
          class="w-full pl-10 pr-4 py-2.5 rounded-xl border border-amber-600/30 bg-[var(--bg-surface)] text-[var(--text-main)] placeholder-zinc-500 focus:outline-none focus:ring-2 focus:ring-amber-500/50 text-sm shadow-sm"
        />
      </div>
      <div class="flex items-center gap-2">
        <button
          type="button"
          class="px-3.5 py-2.5 rounded-xl border text-xs font-semibold transition"
          :class="filterMode === 'all' ? 'bg-amber-500/20 text-amber-400 border-amber-500/50' : 'border-amber-600/30 text-[var(--text-muted)] bg-[var(--bg-surface)]'"
          @click="filterMode = 'all'"
        >
          Все ({{ words.length }})
        </button>
        <button
          type="button"
          class="px-3.5 py-2.5 rounded-xl border text-xs font-semibold transition"
          :class="filterMode === 'review' ? 'bg-amber-500/20 text-amber-400 border-amber-500/50' : 'border-amber-600/30 text-[var(--text-muted)] bg-[var(--bg-surface)]'"
          @click="filterMode = 'review'"
        >
          На повторение
        </button>
      </div>
    </div>

    <!-- Список слов -->
    <div v-if="filteredWords.length > 0" class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div
        v-for="word in filteredWords"
        :key="word.id"
        class="p-4 sm:p-5 rounded-2xl border border-amber-600/30 bg-[var(--bg-surface)] hover:border-amber-500/50 transition-all duration-200 shadow-sm relative group flex flex-col justify-between"
      >
        <div>
          <div class="flex items-start justify-between gap-2 mb-2">
            <div>
              <h3 class="text-lg font-bold text-amber-400 font-serif leading-tight">
                {{ word.word }}
              </h3>
              <p class="text-sm font-medium text-[var(--text-main)] mt-0.5">
                {{ word.translation }}
              </p>
            </div>
            <button
              type="button"
              class="w-8 h-8 rounded-lg border border-red-500/20 text-zinc-500 hover:text-red-400 hover:bg-red-950/20 transition flex items-center justify-center text-xs opacity-0 group-hover:opacity-100"
              title="Удалить слово"
              @click="deleteWord(word.id)"
            >
              🗑️
            </button>
          </div>

          <!-- Контекст предложения -->
          <div v-if="word.context" class="p-2.5 rounded-xl bg-black/20 border border-amber-600/15 text-xs text-[var(--text-muted)] italic mb-3">
            "{{ word.context }}"
          </div>
        </div>

        <div class="flex items-center justify-between text-[11px] text-[var(--text-muted)] pt-3 border-t border-amber-600/20 mt-2">
          <div class="flex items-center gap-1.5">
            <span>🔄</span>
            <span>Повторений: <strong>{{ word.repetition_count || 0 }}</strong></span>
          </div>
          <button
            type="button"
            class="text-amber-500 hover:text-amber-400 font-medium flex items-center gap-1"
            @click="speak(word.word)"
          >
            <span>🔊</span>
            <span>Озвучить</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Заглушка, если пусто -->
    <div v-else class="text-center py-16 p-6 rounded-2xl border border-dashed border-amber-600/30 bg-[var(--bg-surface)]">
      <span class="text-4xl block mb-2">📜</span>
      <h3 class="text-lg font-bold text-amber-400 font-serif mb-1">Слова не найдены</h3>
      <p class="text-xs text-[var(--text-muted)] max-w-sm mx-auto mb-4">
        Добавляйте незнакомые слова во время прохождения уроков или вручную с помощью кнопки выше.
      </p>
    </div>

    <!-- Модальное окно добавления слова -->
    <div
      v-if="showAddModal"
      class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm"
      @click.self="showAddModal = false"
    >
      <div class="w-full max-w-md p-6 rounded-2xl border border-amber-600/40 bg-[var(--bg-surface-elevated)] shadow-2xl relative">
        <h3 class="text-lg font-bold text-amber-400 font-serif mb-4 flex items-center gap-2">
          <span>✍️</span>
          <span>Новое слово в словарь</span>
        </h3>

        <form @submit.prevent="submitAddWord" class="space-y-3.5">
          <div>
            <label class="block text-xs font-semibold text-amber-300 mb-1">Слово на английском</label>
            <input
              v-model="newWord.word"
              required
              type="text"
              placeholder="e.g. Resilient"
              class="w-full px-3.5 py-2 rounded-xl border border-amber-600/30 bg-black/30 text-sm text-[var(--text-main)] focus:outline-none focus:ring-2 focus:ring-amber-500/50"
            />
          </div>
          <div>
            <label class="block text-xs font-semibold text-amber-300 mb-1">Перевод на русский</label>
            <input
              v-model="newWord.translation"
              required
              type="text"
              placeholder="e.g. Жизнестойкий"
              class="w-full px-3.5 py-2 rounded-xl border border-amber-600/30 bg-black/30 text-sm text-[var(--text-main)] focus:outline-none focus:ring-2 focus:ring-amber-500/50"
            />
          </div>
          <div>
            <label class="block text-xs font-semibold text-amber-300 mb-1">Контекст предложения (необязательно)</label>
            <textarea
              v-model="newWord.context"
              rows="2"
              placeholder="e.g. He is resilient under pressure."
              class="w-full px-3.5 py-2 rounded-xl border border-amber-600/30 bg-black/30 text-sm text-[var(--text-main)] focus:outline-none focus:ring-2 focus:ring-amber-500/50"
            ></textarea>
          </div>

          <div class="flex justify-end gap-2 pt-2">
            <button
              type="button"
              class="px-4 py-2 rounded-xl border border-zinc-700 text-xs font-medium text-zinc-300 hover:bg-zinc-800 transition"
              @click="showAddModal = false"
            >
              Отмена
            </button>
            <button
              type="submit"
              class="px-5 py-2 rounded-xl font-bold text-xs bg-amber-500 text-amber-950 hover:bg-amber-400 transition"
            >
              Сохранить
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import apiClient from '../api/axios'

const words = ref([
  { id: 1, word: 'Serendipity', translation: 'Счастливая случайность', context: 'Finding this guild was pure serendipity.', repetition_count: 2 },
  { id: 2, word: 'Eloquent', translation: 'Красноречивый', context: 'She gave an eloquent speech at the council.', repetition_count: 1 },
  { id: 3, word: 'Resilience', translation: 'Жизнестойкость', context: 'Emotional resilience is key for warriors.', repetition_count: 0 }
])

const searchQuery = ref('')
const filterMode = ref('all')
const showAddModal = ref(false)

const newWord = ref({
  word: '',
  translation: '',
  context: ''
})

const filteredWords = computed(() => {
  return words.value.filter(item => {
    const query = searchQuery.value.trim().toLowerCase()
    const matchesQuery = !query ||
      item.word.toLowerCase().includes(query) ||
      item.translation.toLowerCase().includes(query) ||
      (item.context && item.context.toLowerCase().includes(query))

    if (filterMode.value === 'review') {
      return matchesQuery && (item.repetition_count === 0 || item.needs_review)
    }
    return matchesQuery
  })
})

async function fetchDictionary() {
  try {
    const response = await apiClient.get('/api/dictionary')
    if (Array.isArray(response.data) && response.data.length > 0) {
      words.value = response.data
    }
  } catch (err) {
    console.warn('[DictionaryView] Loading fallback words:', err.message)
  }
}

async function submitAddWord() {
  if (!newWord.value.word || !newWord.value.translation) return
  try {
    const response = await apiClient.post('/api/dictionary', newWord.value)
    if (response.data) {
      // Идемпотентное обновление: если слово уже было, обновляем
      const existingIdx = words.value.findIndex(w => w.word.toLowerCase() === newWord.value.word.trim().toLowerCase())
      if (existingIdx !== -1) {
        words.value[existingIdx] = response.data
      } else {
        words.value.unshift(response.data)
      }
    }
  } catch (err) {
    // Локальное сохранение
    words.value.unshift({
      id: Date.now(),
      word: newWord.value.word.trim(),
      translation: newWord.value.translation.trim(),
      context: newWord.value.context.trim(),
      repetition_count: 0
    })
  }

  newWord.value = { word: '', translation: '', context: '' }
  showAddModal.value = false
}

async function deleteWord(id) {
  try {
    await apiClient.delete(`/api/dictionary/${id}`)
  } catch (e) {}
  words.value = words.value.filter(w => w.id !== id)
}

function speak(text) {
  if ('speechSynthesis' in window) {
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = 'en-US'
    window.speechSynthesis.speak(utterance)
  }
}

onMounted(() => {
  fetchDictionary()
})
</script>
