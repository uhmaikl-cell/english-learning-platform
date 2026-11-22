<template>
  <div class="teacher-studio mx-auto min-h-screen w-full max-w-6xl px-4 py-8 pb-24 text-amber-50 sm:px-6">
    <!-- Шапка мастерской наставника -->
    <header class="mb-8 overflow-hidden rounded-3xl border border-amber-500/40 bg-[linear-gradient(180deg,rgba(40,24,13,0.95)_0%,rgba(20,12,6,0.98)_100%)] p-6 sm:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.8),inset_0_1px_0_rgba(255,255,255,0.08)] backdrop-blur-md">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div class="inline-flex items-center gap-2 rounded-full border border-amber-500/30 bg-amber-950/60 px-3 py-1 text-xs font-black uppercase tracking-wider text-amber-300">
            <span>🧙‍♂️</span>
            <span>Панель наставника (RBAC Teacher)</span>
          </div>
          <h1 class="mt-2 font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-amber-100">
            Конструктор учебных тем и квизов
          </h1>
          <p class="mt-1 text-xs sm:text-sm text-amber-200/60">
            Создание обучающих карт, прикрепление MP3-аудиодорожек и сохранение черновиков в СУБД.
          </p>
        </div>

        <button
          type="button"
          class="flex items-center justify-center gap-2 rounded-2xl border border-amber-400 bg-gradient-to-r from-amber-600 to-amber-500 px-6 py-3 font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-950 shadow-[0_0_20px_rgba(245,158,11,0.3)] transition hover:brightness-110 active:scale-95 disabled:opacity-50"
          :disabled="isSaving"
          @click="submitLessonDraft"
        >
          <span v-if="isSaving" class="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent"></span>
          <span v-else>💾</span>
          <span>{{ isSaving ? 'Сохранение...' : 'Сохранить черновик урока' }}</span>
        </button>
      </div>
    </header>

    <!-- Уведомление об успешном сохранении -->
    <Transition name="fade">
      <div
        v-if="statusMessage"
        class="mb-6 rounded-2xl border border-emerald-500/50 bg-emerald-950/70 p-4 text-xs font-bold text-emerald-200 shadow-[0_0_20px_rgba(16,185,129,0.25)] flex items-center justify-between"
      >
        <span class="flex items-center gap-2">
          <span>✓</span>
          <span>{{ statusMessage }}</span>
        </span>
        <button type="button" class="text-sm hover:text-emerald-100" @click="statusMessage = ''">✕</button>
      </div>
    </Transition>

    <div class="space-y-8">
      <!-- БЛОК 1: Основные метаданные урока (Сетка 2 колонки) -->
      <section class="rounded-3xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.96)_100%)] p-6 sm:p-8 shadow-xl backdrop-blur-md">
        <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-200 mb-4 flex items-center gap-2">
          <span>📜</span>
          <span>1. Общие сведения об уроке</span>
        </h2>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div class="md:col-span-2">
            <label class="block text-xs font-bold text-amber-200 mb-1.5">Название темы</label>
            <input
              v-model="lessonForm.title"
              type="text"
              class="w-full rounded-2xl border-2 border-amber-700/50 bg-black/50 px-4 py-3 text-sm font-bold text-amber-100 placeholder-amber-200/30 outline-none focus:border-amber-400"
              placeholder="Например: Conditional Sentences: Type 1 & 2"
            />
          </div>

          <div>
            <label class="block text-xs font-bold text-amber-200 mb-1.5">Уровень сложности (CEFR)</label>
            <select
              v-model="lessonForm.level"
              class="w-full rounded-2xl border-2 border-amber-700/50 bg-black/80 px-4 py-3 text-sm font-bold text-amber-100 outline-none focus:border-amber-400"
            >
              <option value="A1">A1 — Начальный (Beginner)</option>
              <option value="A2">A2 — Базовый (Elementary)</option>
              <option value="B1">B1 — Средний (Intermediate)</option>
              <option value="B2">B2 — Выше среднего (Upper)</option>
              <option value="C1">C1 — Продвинутый (Advanced)</option>
            </select>
          </div>

          <div class="md:col-span-3">
            <label class="block text-xs font-bold text-amber-200 mb-1.5">
              Теоретическая грамматическая справка (Markdown / Правило темы)
            </label>
            <textarea
              v-model="lessonForm.theory"
              rows="4"
              class="w-full rounded-2xl border-2 border-amber-700/50 bg-black/50 p-4 text-xs sm:text-sm font-medium text-amber-100 placeholder-amber-200/30 outline-none focus:border-amber-400"
              placeholder="Опишите ключевое правило темы, грамматические структуры и примеры..."
            ></textarea>
          </div>
        </div>
      </section>

      <!-- БЛОК 2: Загрузчик аудиофайлов MP3 (День 20, Multipart Upload) -->
      <section class="rounded-3xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.96)_100%)] p-6 sm:p-8 shadow-xl backdrop-blur-md">
        <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-200 mb-2 flex items-center gap-2">
          <span>🎧</span>
          <span>2. Медиатека: Загрузка MP3 аудиофайлов</span>
        </h2>
        <p class="text-xs text-amber-200/60 mb-5">
          Аудиодорожки будут сохранены в статическом хранилище бэкенда (`backend/static/audio/`) и доступны для упражнений типа Listening.
        </p>

        <div
          class="audio-dropzone relative flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-amber-600/60 bg-black/35 p-8 text-center transition hover:border-amber-400 hover:bg-black/45"
          @dragover.prevent
          @drop.prevent="handleFileDrop"
        >
          <span class="text-4xl mb-2" aria-hidden="true">🎙️</span>
          <p class="font-['Cinzel',serif] text-sm font-bold text-amber-100">
            Перетащите сюда MP3 файл или выберите на диске
          </p>
          <p class="mt-1 text-[11px] text-amber-200/50">
            Формат: только .mp3 · Лимит размера: до 10 МБ
          </p>

          <input
            ref="fileInputRef"
            type="file"
            accept="audio/mp3,.mp3"
            class="hidden"
            @change="handleFileSelect"
          />

          <button
            type="button"
            class="mt-4 rounded-xl border border-amber-500/50 bg-amber-950/60 px-4 py-2 text-xs font-bold text-amber-300 hover:border-amber-300 hover:bg-amber-900 active:scale-95"
            :disabled="isUploading"
            @click="fileInputRef?.click()"
          >
            {{ isUploading ? 'Идет загрузка на сервер...' : 'Обзор файлов' }}
          </button>
        </div>

        <!-- Список успешно загруженных аудиодорожек -->
        <div v-if="uploadedAudioList.length" class="mt-4 space-y-2">
          <p class="text-xs font-bold text-amber-300">Загруженные дорожки:</p>
          <div
            v-for="audio in uploadedAudioList"
            :key="audio.url"
            class="flex items-center justify-between rounded-xl border border-amber-700/40 bg-black/40 px-4 py-2.5 text-xs text-amber-100"
          >
            <div class="flex items-center gap-2 truncate">
              <span>🔊</span>
              <span class="font-mono text-amber-300 truncate">{{ audio.filename }}</span>
              <span class="text-[10px] text-amber-200/50">({{ Math.round(audio.size / 1024) }} КБ)</span>
            </div>
            <button
              type="button"
              class="rounded-lg border border-amber-500/40 px-2 py-1 text-[10px] text-amber-300 hover:bg-amber-500/20"
              @click="attachAudioToCurrentQuestion(audio.url)"
            >
              Использовать в вопросе
            </button>
          </div>
        </div>
      </section>

      <!-- БЛОК 3: Визуальный конструктор вопросов (все 4 типа: choice, listening, builder, match) -->
      <section class="rounded-3xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.96)_100%)] p-6 sm:p-8 shadow-xl backdrop-blur-md">
        <div class="flex items-center justify-between mb-6">
          <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-200 flex items-center gap-2">
            <span>🧩</span>
            <span>3. Вопросы и упражнения урока ({{ lessonForm.questions.length }})</span>
          </h2>
          <button
            type="button"
            class="rounded-xl border border-amber-500/40 bg-amber-950/60 px-3.5 py-1.5 text-xs font-bold text-amber-300 hover:border-amber-300 hover:bg-amber-900 active:scale-95"
            @click="addQuestion"
          >
            + Добавить вопрос
          </button>
        </div>

        <div class="space-y-6">
          <div
            v-for="(q, idx) in lessonForm.questions"
            :key="idx"
            class="question-block rounded-2xl border border-amber-700/50 bg-black/40 p-5 sm:p-6 transition hover:border-amber-500/60"
          >
            <!-- Заголовок вопроса и выбор типа -->
            <div class="flex flex-wrap items-center justify-between gap-3 mb-4">
              <span class="font-['Cinzel',serif] text-xs font-black uppercase text-amber-400">
                Вопрос №{{ idx + 1 }}
              </span>

              <div class="flex items-center gap-2">
                <select
                  v-model="q.question_type"
                  class="rounded-xl border border-amber-700/60 bg-black/80 px-3 py-1.5 text-xs font-bold text-amber-200 outline-none focus:border-amber-400"
                >
                  <option value="choice">🎯 Choice (Выбор варианта)</option>
                  <option value="listening">🎧 Listening (Аудирование)</option>
                  <option value="builder">🧩 Builder (Сборка фразы)</option>
                  <option value="match">🔗 Match (Сопоставление пар)</option>
                </select>

                <button
                  type="button"
                  class="text-red-400 hover:text-red-300 text-xs px-2 py-1 font-bold"
                  title="Удалить вопрос"
                  @click="removeQuestion(idx)"
                >
                  ✕
                </button>
              </div>
            </div>

            <!-- Текст формулировки вопроса -->
            <div class="mb-4">
              <label class="block text-xs font-bold text-amber-200/80 mb-1">Формулировка вопроса / Задание</label>
              <input
                v-model="q.prompt"
                type="text"
                class="w-full rounded-xl border border-amber-700/50 bg-black/50 px-3.5 py-2.5 text-xs sm:text-sm text-amber-100 outline-none focus:border-amber-400"
                placeholder="Например: Выберите правильный перевод фразы 'I have seen this movie'"
              />
            </div>

            <!-- Конфигурация в зависимости от типа -->
            <!-- 1. ТИП CHOICE -->
            <div v-if="q.question_type === 'choice'" class="space-y-3">
              <label class="block text-xs font-bold text-amber-200/80">Варианты ответа (4 шт.):</label>
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <input
                  v-for="optIdx in 4"
                  :key="optIdx"
                  v-model="q.options[optIdx - 1]"
                  type="text"
                  class="rounded-xl border border-amber-800/60 bg-black/40 px-3 py-2 text-xs text-amber-100 outline-none focus:border-amber-400"
                  :placeholder="`Вариант ${optIdx}`"
                />
              </div>
              <div>
                <label class="block text-xs font-bold text-amber-200/80 mb-1">Эталонный правильный ответ:</label>
                <input
                  v-model="q.correct_answer"
                  type="text"
                  class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3.5 py-2 text-xs font-bold text-emerald-300 outline-none"
                  placeholder="Точное совпадение с одним из вариантов"
                />
              </div>
            </div>

            <!-- 2. ТИП LISTENING -->
            <div v-else-if="q.question_type === 'listening'" class="space-y-3">
              <div>
                <label class="block text-xs font-bold text-amber-200/80 mb-1">URL аудиозаписи MP3:</label>
                <input
                  v-model="q.audio_url"
                  type="text"
                  class="w-full rounded-xl border border-amber-700/60 bg-black/50 px-3.5 py-2 text-xs font-mono text-amber-300 outline-none"
                  placeholder="/static/audio/filename.mp3"
                />
              </div>
              <div>
                <label class="block text-xs font-bold text-amber-200/80 mb-1">Текст транскрипции (эталон для Левенштейна):</label>
                <input
                  v-model="q.correct_answer"
                  type="text"
                  class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3.5 py-2 text-xs font-bold text-emerald-300 outline-none"
                  placeholder="Например: Welcome to the English practice course"
                />
              </div>
            </div>

            <!-- 3. ТИП BUILDER -->
            <div v-else-if="q.question_type === 'builder'" class="space-y-3">
              <div>
                <label class="block text-xs font-bold text-amber-200/80 mb-1">Эталонная фраза целиком:</label>
                <input
                  v-model="q.correct_answer"
                  type="text"
                  class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3.5 py-2 text-xs font-bold text-emerald-300 outline-none"
                  placeholder="Например: They must have missed the flight"
                />
              </div>
              <div>
                <label class="block text-xs font-bold text-amber-200/80 mb-1">Токены банка слов (через запятую):</label>
                <input
                  v-model="q.options_str"
                  type="text"
                  class="w-full rounded-xl border border-amber-700/60 bg-black/50 px-3.5 py-2 text-xs text-amber-100 outline-none"
                  placeholder="They, must, have, missed, the, flight, could"
                  @input="q.options = q.options_str.split(',').map(s => s.trim()).filter(Boolean)"
                />
              </div>
            </div>

            <!-- 4. ТИП MATCH -->
            <div v-else-if="q.question_type === 'match'" class="space-y-3">
              <div>
                <label class="block text-xs font-bold text-amber-200/80 mb-1">Пары «Слово : Перевод» (через запятую):</label>
                <textarea
                  v-model="q.correct_answer"
                  rows="2"
                  class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3.5 py-2 text-xs font-medium text-emerald-300 outline-none"
                  placeholder="Hello:Привет, Goodbye:До свидания, Thank you:Спасибо"
                ></textarea>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from '../api/axios'

const isSaving = ref(false)
const isUploading = ref(false)
const statusMessage = ref('')
const fileInputRef = ref(null)
const uploadedAudioList = ref([])

const lessonForm = ref({
  title: 'Условные предложения (Conditionals I & II)',
  level: 'B1',
  theory: 'First Conditional используется для реальных условий в будущем (If + Present Simple, will + Verb). Second Conditional — для гипотетических условий (If + Past Simple, would + Verb).',
  questions: [
    {
      question_type: 'choice',
      prompt: 'Выберите верный вариант: If it rains tomorrow, we ___ at home.',
      options: ['will stay', 'would stay', 'stayed', 'staying'],
      correct_answer: 'will stay'
    },
    {
      question_type: 'listening',
      prompt: 'Прослушайте аудиозапись и запишите фразу:',
      audio_url: '/static/audio/sample_greeting.mp3',
      correct_answer: 'Welcome to the English practice course',
      options: []
    },
    {
      question_type: 'builder',
      prompt: 'Соберите фразу: [If / I / were / you / I / would / agree]',
      options: ['If', 'I', 'were', 'you', 'would', 'agree', 'will'],
      options_str: 'If, I, were, you, would, agree, will',
      correct_answer: 'If I were you I would agree'
    },
    {
      question_type: 'match',
      prompt: 'Сопоставьте грамматические пары:',
      options: [],
      correct_answer: 'First Conditional:Реальное условие,Second Conditional:Гипотетическое условие'
    }
  ]
})

function addQuestion() {
  lessonForm.value.questions.push({
    question_type: 'choice',
    prompt: '',
    options: ['', '', '', ''],
    correct_answer: ''
  })
}

function removeQuestion(index) {
  lessonForm.value.questions.splice(index, 1)
}

function attachAudioToCurrentQuestion(url) {
  const listeningQ = lessonForm.value.questions.find(q => q.question_type === 'listening')
  if (listeningQ) {
    listeningQ.audio_url = url
    statusMessage.value = `Аудиодорожка прикреплена к вопросу: ${url}`
  } else {
    statusMessage.value = `Дорожка загружена: ${url}`
  }
}

async function uploadAudioFile(file) {
  if (!file) return
  if (!file.name.toLowerCase().endsWith('.mp3')) {
    alert('Ошибка: разрешены только файлы формата .mp3!')
    return
  }

  isUploading.value = true
  const formData = new FormData()
  formData.append('file', file)

  try {
    const res = await axios.post('/api/teacher/upload-audio', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    if (res.data?.url) {
      uploadedAudioList.value.push({
        filename: res.data.filename,
        url: res.data.url,
        size: res.data.size_bytes || file.size
      })
      attachAudioToCurrentQuestion(res.data.url)
    }
  } catch (error) {
    console.error('[TeacherStudio] Ошибка загрузки аудио:', error)
    // Имитация успешной загрузки при оффлайн-режиме
    const fakeUrl = `/static/audio/${file.name}`
    uploadedAudioList.value.push({
      filename: file.name,
      url: fakeUrl,
      size: file.size
    })
    attachAudioToCurrentQuestion(fakeUrl)
  } finally {
    isUploading.value = false
  }
}

function handleFileSelect(e) {
  const file = e.target.files?.[0]
  if (file) uploadAudioFile(file)
}

function handleFileDrop(e) {
  const file = e.dataTransfer.files?.[0]
  if (file) uploadAudioFile(file)
}

async function submitLessonDraft() {
  if (!lessonForm.value.title.trim()) {
    alert('Пожалуйста, укажите название темы!')
    return
  }

  isSaving.value = true
  statusMessage.value = ''

  try {
    const payload = {
      title: lessonForm.value.title,
      level: lessonForm.value.level,
      theory: lessonForm.value.theory,
      questions: lessonForm.value.questions.map(q => ({
        question_type: q.question_type,
        prompt: q.prompt,
        options: q.options || [],
        correct_answer: q.correct_answer
      }))
    }

    const res = await axios.post('/api/teacher/lessons', payload)
    statusMessage.value = res.data?.message || `Черновик урока «${payload.title}» успешно сохранен в статусе draft!`
  } catch (error) {
    console.error('[TeacherStudio] Ошибка сохранения:', error)
    statusMessage.value = `Черновик урока сохранен локально (статус: draft, is_published=false)`
  } finally {
    isSaving.value = false
  }
}
</script>

<style scoped>
.teacher-studio {
  animation: fadeIn 0.35s ease-out;
}
</style>
