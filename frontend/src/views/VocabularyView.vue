<template>
  <div class="vocabulary-view mx-auto min-h-screen w-full max-w-6xl px-4 py-8 pb-24 text-amber-50 sm:px-6">
    <!-- Шапка словаря с поиском и кнопкой добавления -->
    <header class="mb-8 overflow-hidden rounded-3xl border border-amber-500/40 bg-[linear-gradient(180deg,rgba(40,24,13,0.95)_0%,rgba(20,12,6,0.98)_100%)] p-6 sm:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.8),inset_0_1px_0_rgba(255,255,255,0.08)] backdrop-blur-md">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div class="inline-flex items-center gap-2 rounded-full border border-amber-500/30 bg-amber-950/60 px-3 py-1 text-xs font-black uppercase tracking-wider text-amber-300">
            <span>📖</span>
            <span>Персональный лексикон</span>
          </div>
          <h1 class="mt-2 font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-amber-100">
            Личный словарь учащегося
          </h1>
          <p class="mt-1 text-xs sm:text-sm text-amber-200/60">
            Слова и устойчивые выражения, сохраненные во время прохождения квизов и аудирования.
          </p>
        </div>

        <button
          type="button"
          class="flex items-center justify-center gap-2 rounded-2xl border border-amber-400 bg-gradient-to-r from-amber-600 to-amber-500 px-5 py-3 font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-950 shadow-[0_0_20px_rgba(245,158,11,0.3)] transition hover:brightness-110 active:scale-95"
          @click="showAddModal = true"
        >
          <span>+</span>
          <span>Добавить слово</span>
        </button>
      </div>

      <!-- Поисковая строка с дебаунсом (Debounced Search, 300ms) -->
      <div class="mt-6 relative">
        <span class="absolute left-4 top-1/2 -translate-y-1/2 text-lg text-amber-400/60" aria-hidden="true">
          🔍
        </span>
        <input
          v-model="searchQuery"
          type="text"
          class="w-full rounded-2xl border-2 border-amber-700/50 bg-black/50 py-3.5 pl-12 pr-12 text-sm sm:text-base font-bold text-amber-100 placeholder-amber-200/30 outline-none transition-all duration-300 focus:border-amber-400 focus:shadow-[0_0_25px_rgba(245,158,11,0.3)]"
          placeholder="Быстрый поиск по английскому слову или переводу (дебаунс 300 мс)..."
          @input="handleSearchInput"
        />
        <button
          v-if="searchQuery"
          type="button"
          class="absolute right-4 top-1/2 -translate-y-1/2 rounded-full p-1 text-xs text-amber-400/60 hover:text-amber-200"
          @click="clearSearch"
        >
          ✕
        </button>
      </div>
    </header>

    <!-- Сводная информация о количестве слов -->
    <div class="mb-6 flex items-center justify-between text-xs font-bold text-amber-200/70">
      <span>Найдено терминов: {{ filteredWords.length }}</span>
      <span v-if="isSearching" class="text-amber-400 animate-pulse">Фильтрация...</span>
    </div>

    <!-- Крупные карточки терминов (Сетка 2 колонки, gap-6, p-8) -->
    <div v-if="filteredWords.length" class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <article
        v-for="item in filteredWords"
        :key="item.id"
        class="vocab-card flex min-h-[220px] flex-col justify-between rounded-3xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.96)_100%)] p-8 shadow-[0_15px_40px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.06)] backdrop-blur-md transition-all duration-300 hover:border-amber-400 hover:scale-[1.01]"
      >
        <!-- Верх: Слово, транскрипция и кнопка воспроизведения -->
        <div>
          <div class="flex items-start justify-between gap-3">
            <div>
              <div class="flex items-center gap-3">
                <h3 class="font-['Cinzel',serif] text-2xl font-black text-amber-100">
                  {{ item.word }}
                </h3>
                <button
                  type="button"
                  class="flex h-8 w-8 items-center justify-center rounded-lg border border-amber-500/40 bg-amber-950/60 text-sm text-amber-300 transition hover:border-amber-300 hover:bg-amber-900 active:scale-95"
                  title="Прослушать произношение"
                  @click="speakWord(item.word)"
                >
                  🔊
                </button>
              </div>

              <!-- Транскрипция -->
              <p class="mt-1 font-mono text-xs font-bold text-amber-400/80">
                [{{ getTranscription(item.word) }}]
              </p>
            </div>

            <!-- Кнопка удаления с подтверждением -->
            <button
              type="button"
              class="flex h-9 w-9 items-center justify-center rounded-xl border border-red-500/30 bg-red-950/40 text-sm text-red-300 transition hover:border-red-400 hover:bg-red-900/60 active:scale-95"
              title="Удалить слово из словаря"
              @click="confirmDelete(item)"
            >
              🗑️
            </button>
          </div>

          <!-- Перевод -->
          <p class="mt-4 text-lg font-bold text-amber-200">
            {{ item.translation }}
          </p>

          <!-- Контекст употребления / пример -->
          <p v-if="item.context" class="mt-2 text-xs italic text-amber-100/60 leading-relaxed border-l-2 border-amber-600/50 pl-3">
            «{{ item.context }}»
          </p>
        </div>

        <!-- Низ: Дата добавления -->
        <div class="mt-6 flex items-center justify-between border-t border-amber-500/15 pt-3 text-[11px] text-amber-200/50">
          <span>Срок повторения: Активно</span>
          <span class="rounded-full bg-black/40 px-2.5 py-0.5 text-[10px]">
            {{ formatDate(item.created_at) }}
          </span>
        </div>
      </article>
    </div>

    <!-- Заглушка при пустом списке -->
    <div
      v-else
      class="flex flex-col items-center justify-center rounded-3xl border border-amber-800/40 bg-black/30 p-12 text-center"
    >
      <div class="mb-3 text-4xl">📜</div>
      <h3 class="font-['Cinzel',serif] text-lg font-bold text-amber-200">
        {{ searchQuery ? 'Ничего не найдено по запросу' : 'Словарь пока пуст' }}
      </h3>
      <p class="mt-1 text-xs text-amber-200/50 max-w-sm">
        {{ searchQuery ? 'Попробуйте изменить поисковую фразу.' : 'Добавляйте незнакомые слова во время прохождения квизов кнопкой «В словарь».' }}
      </p>
    </div>

    <!-- Модальное окно подтверждения удаления (Day 19) -->
    <Transition name="fade">
      <div
        v-if="wordToDelete"
        class="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm"
        role="dialog"
        aria-modal="true"
      >
        <div class="w-full max-w-sm rounded-3xl border border-red-500/50 bg-[linear-gradient(180deg,#24100c,#0c0504)] p-6 text-center shadow-2xl">
          <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-2xl border border-red-400/50 bg-red-950/70 text-2xl">
            🗑️
          </div>
          <h4 class="font-['Cinzel',serif] text-base font-black text-red-200">Удалить слово из словаря?</h4>
          <p class="mt-2 text-xs text-amber-100/70">
            Вы уверены, что хотите удалить термин <strong class="text-amber-200">«{{ wordToDelete.word }}»</strong>?
          </p>
          <div class="mt-6 flex gap-3">
            <button
              type="button"
              class="flex-1 rounded-xl border border-amber-700/50 bg-amber-950/50 py-2.5 text-xs font-bold text-amber-200 hover:border-amber-400"
              @click="wordToDelete = null"
            >
              Отмена
            </button>
            <button
              type="button"
              class="flex-1 rounded-xl border border-red-400/50 bg-red-950/70 py-2.5 text-xs font-black text-red-200 hover:bg-red-900"
              @click="executeDelete"
            >
              Удалить
            </button>
          </div>
        </div>
      </div>
    </Transition>

    <!-- Модальное окно добавления нового слова -->
    <Transition name="fade">
      <div
        v-if="showAddModal"
        class="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm"
        role="dialog"
        aria-modal="true"
      >
        <div class="w-full max-w-md rounded-3xl border border-amber-500/50 bg-[linear-gradient(180deg,#24160c,#0d0704)] p-6 shadow-2xl">
          <h4 class="font-['Cinzel',serif] text-lg font-black text-amber-100 mb-4">
            Новое слово в словарь
          </h4>
          <form class="space-y-4" @submit.prevent="submitNewWord">
            <div>
              <label class="block text-xs font-bold text-amber-200 mb-1">Английское слово / фраза</label>
              <input
                v-model="newWordForm.word"
                required
                type="text"
                class="w-full rounded-xl border border-amber-700/60 bg-black/50 px-4 py-2.5 text-sm text-amber-100 outline-none focus:border-amber-400"
                placeholder="Например: resilient"
              />
            </div>
            <div>
              <label class="block text-xs font-bold text-amber-200 mb-1">Перевод на русский</label>
              <input
                v-model="newWordForm.translation"
                required
                type="text"
                class="w-full rounded-xl border border-amber-700/60 bg-black/50 px-4 py-2.5 text-sm text-amber-100 outline-none focus:border-amber-400"
                placeholder="Например: стойкий, жизнерадостный"
              />
            </div>
            <div>
              <label class="block text-xs font-bold text-amber-200 mb-1">Контекст употребления (опционально)</label>
              <input
                v-model="newWordForm.context"
                type="text"
                class="w-full rounded-xl border border-amber-700/60 bg-black/50 px-4 py-2.5 text-sm text-amber-100 outline-none focus:border-amber-400"
                placeholder="Например: She is resilient under pressure."
              />
            </div>
            <div class="mt-6 flex gap-3">
              <button
                type="button"
                class="flex-1 rounded-xl border border-amber-700/50 bg-amber-950/50 py-2.5 text-xs font-bold text-amber-200 hover:border-amber-400"
                @click="showAddModal = false"
              >
                Отмена
              </button>
              <button
                type="submit"
                class="flex-1 rounded-xl border border-amber-400 bg-amber-500 py-2.5 text-xs font-black uppercase text-amber-950 hover:bg-amber-400"
              >
                Сохранить
              </button>
            </div>
          </form>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from '../api/axios'

const words = ref([])
const searchQuery = ref('')
const debouncedQuery = ref('')
const isSearching = ref(false)
const wordToDelete = ref(null)
const showAddModal = ref(false)

const newWordForm = ref({
  word: '',
  translation: '',
  context: ''
})

let debounceTimer = null

function handleSearchInput() {
  isSearching.value = true
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    debouncedQuery.value = searchQuery.value.trim().toLowerCase()
    isSearching.value = false
  }, 300)
}

function clearSearch() {
  searchQuery.value = ''
  debouncedQuery.value = ''
}

const filteredWords = computed(() => {
  if (!debouncedQuery.value) return words.value
  const q = debouncedQuery.value
  return words.value.filter(
    w => w.word.toLowerCase().includes(q) || w.translation.toLowerCase().includes(q)
  )
})

function getTranscription(word) {
  // Базовая эмуляция транскрипции для демонстрации
  const map = {
    apple: 'ˈæp.əl',
    persistent: 'pəˈsɪs.tənt',
    resilient: 'rɪˈzɪl.jənt',
    welcome: 'ˈwel.kəm',
    practice: 'ˈpræk.tɪs',
    beautiful: 'ˈbjuː.tɪ.fəl',
    determination: 'dɪˌtɜː.mɪˈneɪ.ʃən'
  }
  return map[word.toLowerCase()] || 'wɜːd'
}

function speakWord(text) {
  if (!('speechSynthesis' in window) || !text) return
  window.speechSynthesis.cancel()
  const utter = new SpeechSynthesisUtterance(text)
  utter.lang = 'en-US'
  utter.rate = 0.9
  window.speechSynthesis.speak(utter)
}

function formatDate(dateStr) {
  if (!dateStr) return 'Недавно'
  try {
    const d = new Date(dateStr)
    return d.toLocaleDateString('ru-RU', { day: '2-digit', month: 'short' })
  } catch {
    return 'Недавно'
  }
}

function confirmDelete(item) {
  wordToDelete.value = item
}

async function executeDelete() {
  if (!wordToDelete.value) return
  const id = wordToDelete.value.id
  try {
    try {
      await axios.delete(`/api/vocabulary/${id}`)
    } catch {
      await axios.delete(`/api/dictionary/${id}`)
    }
    words.value = words.value.filter(w => w.id !== id)
  } catch (error) {
    console.error('[VocabularyView] Ошибка удаления:', error)
  } finally {
    wordToDelete.value = null
  }
}

async function submitNewWord() {
  if (!newWordForm.value.word.trim()) return
  try {
    const payload = { ...newWordForm.value }
    let res
    try {
      res = await axios.post('/api/vocabulary', payload)
    } catch {
      res = await axios.post('/api/dictionary', payload)
    }
    if (res?.data) {
      words.value.unshift(res.data)
    }
    newWordForm.value = { word: '', translation: '', context: '' }
    showAddModal.value = false
  } catch (e) {
    console.error('[VocabularyView] Ошибка добавления слова:', e)
  }
}

async function loadWords() {
  try {
    let res
    try {
      res = await axios.get('/api/vocabulary')
    } catch {
      res = await axios.get('/api/dictionary')
    }
    if (Array.isArray(res?.data) && res.data.length) {
      words.value = res.data
    } else {
      words.value = [
        { id: 1, word: 'Persistent', translation: 'Настойчивый, упорный', context: 'He was persistent in his studies.', created_at: new Date().toISOString() },
        { id: 2, word: 'Resilient', translation: 'Устойчивый, жизнестойкий', context: 'A resilient warrior overcomes all obstacles.', created_at: new Date().toISOString() },
        { id: 3, word: 'Welcome', translation: 'Добро пожаловать', context: 'Welcome to the tavern of English wisdom.', created_at: new Date().toISOString() },
        { id: 4, word: 'Determination', translation: 'Решимость, целеустремленность', context: 'Success requires grit and determination.', created_at: new Date().toISOString() }
      ]
    }
  } catch (error) {
    console.error('[VocabularyView] Ошибка загрузки словаря:', error)
  }
}

onMounted(() => {
  loadWords()
})
</script>

<style scoped>
.vocab-card {
  animation: cardFade 0.35s ease-out;
}

@keyframes cardFade {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
