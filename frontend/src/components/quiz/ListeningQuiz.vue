<template>
  <div class="listening-quiz-container w-full">
    <!-- Фокусная крупная карточка аудирования (на ~50% экрана) -->
    <div
      class="listening-card relative flex min-h-[46vh] sm:min-h-[50vh] flex-col justify-between overflow-hidden rounded-3xl border border-amber-500/40 bg-[linear-gradient(180deg,rgba(40,24,13,0.96)_0%,rgba(22,13,7,0.98)_60%,rgba(12,7,4,0.99)_100%)] p-6 sm:p-8 shadow-[0_24px_60px_-16px_rgba(0,0,0,0.9),0_0_35px_-10px_rgba(245,158,11,0.25),inset_0_1px_0_rgba(255,255,255,0.08)] transition-all duration-300"
    >
      <!-- Фоновый декоративный паттерн звуковых волн -->
      <div class="pointer-events-none absolute inset-0 opacity-10" aria-hidden="true">
        <div class="absolute -right-16 -top-16 h-72 w-72 rounded-full bg-amber-500/20 blur-3xl"></div>
        <div class="absolute -bottom-16 -left-16 h-72 w-72 rounded-full bg-amber-700/20 blur-3xl"></div>
      </div>

      <!-- Верхняя часть: Шапка задания и элементы управления аудио -->
      <div class="relative z-10">
        <div class="mb-4 flex items-center justify-between gap-3">
          <div class="inline-flex items-center gap-2 rounded-full border border-amber-500/30 bg-amber-950/60 px-3 py-1 text-xs font-black uppercase tracking-wider text-amber-300">
            <span class="text-sm">🎧</span>
            <span>Аудирование</span>
          </div>
          <AddToDictionaryBtn
            v-if="question?.correct_answer"
            :word="question.correct_answer"
            :translation="question.prompt || 'Фраза из аудирования'"
          />
        </div>

        <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-100 sm:text-2xl drop-shadow">
          {{ question?.prompt || 'Прослушайте аудиозапись и введите услышанную фразу:' }}
        </h2>

        <!-- Визуализатор воспроизведения и пульт плеера -->
        <div class="mt-6 flex flex-col items-center justify-center gap-4 rounded-2xl border border-amber-800/40 bg-black/35 p-5 sm:p-6 backdrop-blur-sm">
          <!-- Анимированная звуковая волна при воспроизведении -->
          <div class="flex items-center justify-center gap-1.5 h-12" aria-hidden="true">
            <span
              v-for="bar in 9"
              :key="bar"
              class="w-1.5 rounded-full bg-gradient-to-t from-amber-600 to-amber-300 transition-all duration-200"
              :class="isPlaying ? 'animate-audio-bar' : 'h-3 opacity-40'"
              :style="{ animationDelay: `${bar * 120}ms`, height: isPlaying ? undefined : '12px' }"
            ></span>
          </div>

          <!-- Скрытый HTML5 Audio элемент -->
          <audio
            ref="audioRef"
            :src="audioSource"
            preload="auto"
            @play="isPlaying = true"
            @pause="isPlaying = false"
            @ended="isPlaying = false"
          ></audio>

          <!-- Кнопки управления скоростью и повтором -->
          <div class="flex w-full flex-wrap items-center justify-center gap-3">
            <button
              type="button"
              class="flex min-h-[46px] flex-1 min-w-[140px] items-center justify-center gap-2 rounded-xl border border-amber-400/50 bg-amber-500/20 px-5 py-2.5 text-xs font-black uppercase tracking-wider text-amber-200 shadow-[0_0_15px_rgba(245,158,11,0.2)] transition-all duration-200 hover:bg-amber-500/30 hover:scale-[1.02] active:scale-95"
              @click="playAudio(1.0)"
            >
              <span class="text-base">🔊</span>
              <span>Повтор (1.0×)</span>
            </button>

            <button
              type="button"
              class="flex min-h-[46px] flex-1 min-w-[140px] items-center justify-center gap-2 rounded-xl border px-5 py-2.5 text-xs font-black uppercase tracking-wider transition-all duration-200 active:scale-95"
              :class="[
                playbackRate === 0.75
                  ? 'border-amber-400 bg-amber-400/25 text-amber-100 shadow-[0_0_15px_rgba(251,191,36,0.3)]'
                  : 'border-amber-700/50 bg-amber-950/40 text-amber-200/80 hover:border-amber-400/60 hover:text-amber-100'
              ]"
              @click="toggleSlowPlayback"
            >
              <span class="text-base">🐢</span>
              <span>Медленно (0.75×)</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Средняя/Нижняя часть: Поле ввода ответа с поддержкой клавиатур мобильных ОС -->
      <div class="relative z-10 mt-6 space-y-4">
        <div class="relative">
          <input
            ref="inputRef"
            v-model="userAnswer"
            type="text"
            inputmode="text"
            autocomplete="off"
            autocorrect="off"
            autocapitalize="none"
            spellcheck="false"
            class="w-full rounded-2xl border-2 border-amber-700/60 bg-black/50 px-5 py-4 text-base sm:text-lg font-bold text-amber-50 placeholder-amber-200/30 outline-none transition-all duration-300 focus:border-amber-400 focus:shadow-[0_0_25px_rgba(245,158,11,0.35)] disabled:opacity-60"
            :placeholder="placeholderText"
            :disabled="isChecked || isChecking"
            @keyup.enter="handleEnterKey"
          />
          <button
            v-if="userAnswer && !isChecked"
            type="button"
            class="absolute right-4 top-1/2 -translate-y-1/2 rounded-full p-1 text-xs text-amber-400/60 hover:text-amber-200"
            aria-label="Очистить поле"
            @click="userAnswer = ''"
          >
            ✕
          </button>
        </div>

        <!-- Плашка обратной связи с мягким допуском опечатки «Почти верно» -->
        <Transition name="fade">
          <div
            v-if="isChecked && feedback"
            class="feedback-banner rounded-2xl border p-4 backdrop-blur-md transition-all duration-300"
            :class="[
              feedback.is_almost_correct
                ? 'border-amber-400/60 bg-amber-900/40 text-amber-100 shadow-[0_0_20px_rgba(245,158,11,0.25)]'
                : feedback.is_correct
                  ? 'border-emerald-500/60 bg-emerald-950/60 text-emerald-100 shadow-[0_0_20px_rgba(16,185,129,0.25)]'
                  : 'border-red-500/60 bg-red-950/60 text-red-100 shadow-[0_0_20px_rgba(239,68,68,0.25)]'
            ]"
          >
            <div class="flex items-start gap-3">
              <span class="text-2xl" aria-hidden="true">
                {{ feedback.is_almost_correct ? '⚡' : feedback.is_correct ? '✓' : '✕' }}
              </span>
              <div class="flex-1">
                <div class="flex items-center gap-2">
                  <h4 class="font-['Cinzel',serif] text-sm font-black uppercase tracking-wider">
                    {{ feedback.is_almost_correct ? 'Почти верно! (Допущена опечатка)' : feedback.is_correct ? 'Идеально верно!' : 'Ошибка!' }}
                  </h4>
                  <span
                    v-if="feedback.is_correct || feedback.is_almost_correct"
                    class="rounded-full border border-emerald-400/40 bg-emerald-500/20 px-2 py-0.5 text-[10px] font-black text-emerald-300"
                  >
                    +{{ feedback.earned_xp || 15 }} XP
                  </span>
                </div>
                <p class="mt-1 text-xs leading-relaxed opacity-90">{{ feedback.message }}</p>
                <p v-if="feedback.correct_answer && !feedback.is_correct" class="mt-2 text-xs font-semibold text-amber-200">
                  <span class="opacity-75">Эталон:</span> «{{ feedback.correct_answer }}»
                </p>
              </div>
            </div>
          </div>
        </Transition>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from '../../api/axios'
import AddToDictionaryBtn from '../common/AddToDictionaryBtn.vue'

const props = defineProps({
  question: {
    type: Object,
    required: true
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['check', 'answer-change'])

const userAnswer = ref('')
const isPlaying = ref(false)
const playbackRate = ref(1.0)
const isChecking = ref(false)
const isChecked = ref(false)
const feedback = ref(null)

const audioRef = ref(null)
const inputRef = ref(null)

const placeholderText = computed(() => {
  return 'Введите услышанное предложение по-английски...'
})

// Источник аудиофайла: статический эндпоинт бэкенда либо синтез речи
const audioSource = computed(() => {
  if (props.question?.audio_url) {
    return props.question.audio_url
  }
  return `/static/audio/sample_greeting.mp3`
})

function playAudio(rate = 1.0) {
  playbackRate.value = rate
  if (audioRef.value) {
    audioRef.value.playbackRate = rate
    audioRef.value.currentTime = 0
    audioRef.value.play().catch(() => {
      // Фолбэк на встроенный браузерный SpeechSynthesis при отсутствии файла
      speakBrowser(props.question?.correct_answer || props.question?.prompt, rate)
    })
  } else {
    speakBrowser(props.question?.correct_answer || props.question?.prompt, rate)
  }
}

function toggleSlowPlayback() {
  const newRate = playbackRate.value === 0.75 ? 1.0 : 0.75
  playAudio(newRate)
}

function speakBrowser(text, rate = 1.0) {
  if (!('speechSynthesis' in window) || !text) return
  window.speechSynthesis.cancel()
  const utter = new SpeechSynthesisUtterance(text)
  utter.lang = 'en-US'
  utter.rate = rate
  utter.onstart = () => { isPlaying.value = true }
  utter.onend = () => { isPlaying.value = false }
  utter.onerror = () => { isPlaying.value = false }
  window.speechSynthesis.speak(utter)
}

async function verifyAudioAnswer() {
  if (!userAnswer.value.trim() || isChecking.value || isChecked.value) return
  isChecking.value = true

  try {
    const res = await axios.post(`/api/questions/${props.question.id}/check-audio`, {
      user_answer: userAnswer.value.trim()
    })

    feedback.value = res.data
    isChecked.value = true
    emit('check', res.data)
  } catch (error) {
    console.error('[ListeningQuiz] Ошибка верификации ответа:', error)
    // Локальный расчет на основе нечеткого сравнения при сбое сети
    const isExact = userAnswer.value.trim().toLowerCase() === (props.question.correct_answer || '').trim().toLowerCase()
    feedback.value = {
      is_correct: isExact,
      is_almost_correct: false,
      message: isExact ? 'Ответ зачтен!' : 'Неверный ответ',
      earned_xp: isExact ? 15 : 0
    }
    isChecked.value = true
    emit('check', feedback.value)
  } finally {
    isChecking.value = false
  }
}

function handleEnterKey() {
  if (!isChecked.value) {
    verifyAudioAnswer()
  }
}

onMounted(() => {
  // Автоматический фокус в поле ввода для удобства
  setTimeout(() => {
    inputRef.value?.focus()
  }, 400)
})

defineExpose({
  verifyAudioAnswer,
  playAudio,
  getUserAnswer: () => userAnswer.value
})
</script>

<style scoped>
@keyframes audioWave {
  0%, 100% {
    height: 8px;
  }
  50% {
    height: 38px;
  }
}

.animate-audio-bar {
  animation: audioWave 0.8s ease-in-out infinite;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
