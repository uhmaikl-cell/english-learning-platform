<template>
  <div class="listening-quiz-container w-full">
    <div
      class="listening-card relative flex min-h-[38vh] flex-col justify-between overflow-hidden rounded-2xl border border-amber-500/35 bg-[linear-gradient(180deg,rgba(32,19,10,0.92)_0%,rgba(16,9,5,0.97)_100%)] p-4 sm:p-6 shadow-[inset_0_2px_18px_rgba(0,0,0,0.65)] transition-all duration-300"
    >
      <!-- Верхняя часть: Плеер с Play/Pause, Повтором и Скоростью 1.0x / 0.75x -->
      <div class="relative z-10">
        <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
          <span class="inline-flex items-center gap-1.5 rounded-full border border-amber-500/35 bg-amber-950/65 px-3 py-1 text-[10px] font-black uppercase tracking-wider text-amber-300">
            <span>🎧</span>
            <span>{{ isComprehension ? 'Аудирование на понимание' : 'Диктант со слуха' }}</span>
          </span>
          <span v-if="voiceLabel" class="text-[10px] font-semibold text-amber-200/45">
            🎙️ {{ voiceLabel }}
          </span>
        </div>

        <!-- Визуализатор воспроизведения и пульт плеера -->
        <div class="flex flex-col items-center justify-center gap-4 rounded-2xl border border-amber-800/45 bg-black/40 p-4 sm:p-5">
          <div class="flex h-10 items-center justify-center gap-1.5" aria-hidden="true">
            <span
              v-for="bar in 11"
              :key="bar"
              class="w-1.5 rounded-full bg-gradient-to-t from-amber-600 to-amber-300 transition-all duration-200"
              :class="isPlaying ? 'animate-audio-bar' : 'h-2.5 opacity-35'"
              :style="{ animationDelay: `${bar * 95}ms`, height: isPlaying ? undefined : '10px' }"
            ></span>
          </div>

          <audio
            ref="audioRef"
            :src="resolvedAudioUrl"
            preload="auto"
            @play="isPlaying = true"
            @pause="isPlaying = false"
            @ended="isPlaying = false"
            @error="handleAudioError"
          ></audio>

          <div class="flex w-full flex-wrap items-center justify-center gap-2.5">
            <!-- Play / Pause -->
            <button
              type="button"
              class="flex min-h-[44px] flex-1 min-w-[130px] items-center justify-center gap-2 rounded-xl border border-amber-400/60 bg-gradient-to-r from-amber-600 to-amber-500 px-4 py-2 text-xs font-black uppercase tracking-wider text-amber-950 shadow-[0_0_16px_rgba(245,158,11,0.3)] transition hover:brightness-110 active:scale-95"
              @click="togglePlayPause"
            >
              <span class="text-sm">{{ isPlaying ? '⏸️' : '▶️' }}</span>
              <span>{{ isPlaying ? 'Пауза' : 'Слушать' }}</span>
            </button>

            <!-- Повтор -->
            <button
              type="button"
              class="flex min-h-[44px] items-center justify-center gap-1.5 rounded-xl border border-amber-600/50 bg-amber-950/60 px-3.5 py-2 text-xs font-bold text-amber-200 transition hover:border-amber-400 hover:bg-amber-900/50 active:scale-95"
              title="Повторить с начала"
              @click="playAudio(playbackRate)"
            >
              <span>↻</span>
              <span>Повтор</span>
            </button>

            <!-- Переключатель скорости 1.0x / 0.75x -->
            <button
              type="button"
              class="flex min-h-[44px] items-center justify-center gap-1.5 rounded-xl border px-3.5 py-2 text-xs font-black transition active:scale-95"
              :class="
                playbackRate === 0.75
                  ? 'border-amber-300 bg-amber-400/25 text-amber-100 shadow-[0_0_14px_rgba(251,191,36,0.3)]'
                  : 'border-amber-700/50 bg-black/40 text-amber-200/75 hover:border-amber-400/60'
              "
              @click="toggleSlowPlayback"
            >
              <span>🐢</span>
              <span>{{ playbackRate === 0.75 ? '0.75× (Медленно)' : '1.0×' }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Нижняя часть: Либо выбор ответа (comprehension), либо ввод текста (dictation) -->
      <div class="relative z-10 mt-5 space-y-3">
        <!-- Режим понимания на слух -->
        <div v-if="isComprehension">
          <QuizChoice
            :options="choicesList"
            :model-value="userAnswer"
            :disabled="disabled || isChecking"
            :status="choiceStatus"
            :correct-answer="feedback?.correct_answer || ''"
            layout="single"
            @update:model-value="onSelectChoice"
          />
        </div>

        <!-- Режим диктанта (ввод текста) -->
        <div v-else class="relative">
          <input
            ref="inputRef"
            v-model="userAnswer"
            type="text"
            inputmode="text"
            autocomplete="off"
            autocorrect="off"
            autocapitalize="none"
            spellcheck="false"
            class="w-full rounded-2xl border-2 border-amber-700/60 bg-black/50 px-4 py-3.5 pr-10 text-sm sm:text-base font-bold text-amber-50 placeholder-amber-200/30 outline-none transition focus:border-amber-400 focus:shadow-[0_0_22px_rgba(245,158,11,0.3)] disabled:opacity-65"
            placeholder="Введите услышанное предложение на английском..."
            :disabled="disabled || isChecking"
            @input="onTextInput"
            @keyup.enter="handleEnterKey"
          />
          <button
            v-if="userAnswer && !disabled"
            type="button"
            class="absolute right-3 top-1/2 -translate-y-1/2 rounded-full p-1 text-xs text-amber-400/60 hover:text-amber-200"
            aria-label="Очистить поле"
            @click="clearInput"
          >
            ✕
          </button>
        </div>

        <!-- Подсветка опечаток / перевод после проверки -->
        <div
          v-if="feedback && feedback.typo_details?.length"
          class="rounded-xl border border-amber-400/40 bg-amber-950/45 px-3.5 py-2.5 text-xs text-amber-100"
        >
          <p class="font-bold text-amber-300 mb-1">
            {{ feedback.is_almost_correct ? 'Разбор опечаток:' : 'Слова с ошибками (исправьте перед повторной проверкой):' }}
          </p>
          <div class="flex flex-wrap gap-2">
            <span
              v-for="(t, i) in feedback.typo_details"
              :key="i"
              class="rounded-lg border border-amber-500/35 bg-black/40 px-2 py-0.5 text-[11px]"
            >
              <span v-if="t.actual" class="text-red-300 line-through mr-1">{{ t.actual }}</span>
              <span v-else class="text-amber-300/80">[пропущено слово]</span>
              <span v-if="feedback.is_almost_correct && t.expected" class="text-emerald-300 font-bold">→ {{ t.expected }}</span>
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import apiClient from '../../api/axios'
import QuizChoice from './QuizChoice.vue'

const props = defineProps({
  question: { type: Object, required: true },
  disabled: { type: Boolean, default: false },
  preview: { type: Boolean, default: false }
})

const emit = defineEmits(['check', 'answer-change', 'checking'])

const userAnswer = ref('')
const isPlaying = ref(false)
const playbackRate = ref(1.0)
const isChecking = ref(false)
const feedback = ref(null)
const audioLoadFailed = ref(false)

const audioRef = ref(null)
const inputRef = ref(null)

const optionsObj = computed(() => {
  const opts = props.question?.options
  return opts && typeof opts === 'object' && !Array.isArray(opts) ? opts : {}
})

const choicesList = computed(() => {
  if (Array.isArray(optionsObj.value.choices)) {
    return optionsObj.value.choices.map(String)
  }
  return []
})

const isComprehension = computed(() => {
  return optionsObj.value.mode === 'comprehension' || choicesList.value.length > 0
})

const voiceLabel = computed(() => {
  const v = optionsObj.value.voice || ''
  if (v.includes('en-GB')) return 'Британский акцент (UK)'
  if (v.includes('en-US')) return 'Американский акцент (US)'
  return ''
})

const resolvedAudioUrl = computed(() => {
  const raw = props.question?.audio_url || optionsObj.value.audio_url || ''
  if (!raw) return ''
  if (raw.startsWith('http://') || raw.startsWith('https://')) return raw
  const apiBase = import.meta.env.VITE_API_URL || ''
  if (apiBase && raw.startsWith('/static')) {
    return `${apiBase.replace(/\/$/, '')}${raw}`
  }
  return raw
})

const choiceStatus = computed(() => {
  if (!feedback.value) return ''
  return feedback.value.is_correct ? 'correct' : 'wrong'
})

function speakFallback(rate = 1.0) {
  const text =
    optionsObj.value.audio_script ||
    props.question?.correct_answer ||
    props.question?.prompt ||
    ''
  if (!('speechSynthesis' in window) || !text) return
  window.speechSynthesis.cancel()
  const utter = new SpeechSynthesisUtterance(text)
  utter.lang = optionsObj.value.voice?.includes('en-GB') ? 'en-GB' : 'en-US'
  const voices = window.speechSynthesis.getVoices?.() || []
  const enVoice = voices.find((v) => v.lang.startsWith(utter.lang)) || voices.find((v) => v.lang.startsWith('en'))
  if (enVoice) utter.voice = enVoice
  utter.rate = rate
  utter.onstart = () => { isPlaying.value = true }
  utter.onend = () => { isPlaying.value = false }
  utter.onerror = () => { isPlaying.value = false }
  window.speechSynthesis.speak(utter)
}

function handleAudioError() {
  audioLoadFailed.value = true
  isPlaying.value = false
}

function playAudio(rate = playbackRate.value) {
  playbackRate.value = rate
  if (!resolvedAudioUrl.value || audioLoadFailed.value || !audioRef.value) {
    speakFallback(rate)
    return
  }
  try {
    audioRef.value.playbackRate = rate
    audioRef.value.currentTime = 0
    const playPromise = audioRef.value.play()
    if (playPromise && typeof playPromise.catch === 'function') {
      playPromise.catch(() => {
        audioLoadFailed.value = true
        speakFallback(rate)
      })
    }
  } catch {
    speakFallback(rate)
  }
}

function togglePlayPause() {
  if (isPlaying.value) {
    if (audioRef.value && !audioRef.value.paused) {
      audioRef.value.pause()
    }
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel()
    }
    isPlaying.value = false
  } else {
    playAudio(playbackRate.value)
  }
}

function toggleSlowPlayback() {
  const nextRate = playbackRate.value === 0.75 ? 1.0 : 0.75
  playAudio(nextRate)
}

function onSelectChoice(val) {
  if (props.disabled || isChecking.value) return
  userAnswer.value = val
  feedback.value = null
  emit('answer-change', val)
}

function onTextInput() {
  feedback.value = null
  emit('answer-change', userAnswer.value)
}

function clearInput() {
  userAnswer.value = ''
  feedback.value = null
  emit('answer-change', '')
}

function normalizePlainText(text) {
  return String(text || '')
    .toLowerCase()
    .replace(/[’‘`]/g, "'")
    .replace(/[^a-zа-яё0-9'\s]/gi, ' ')
    .replace(/\s+/g, ' ')
    .trim()
}

function evaluateListeningFallback(userAns) {
  const targetRaw = String(props.question?.correct_answer || '').trim()
  const normUser = normalizePlainText(userAns)
  const normTarget = normalizePlainText(targetRaw)

  if (isComprehension.value) {
    const ok = String(userAns || '').trim().toLowerCase() === targetRaw.toLowerCase()
    return {
      is_correct: ok,
      is_almost_correct: false,
      similarity_percent: ok ? 100 : 0,
      typo_details: [],
      earned_xp: ok ? 15 : 0,
      correct_answer: targetRaw,
      explanation: props.question?.explanation || '',
      message: ok ? 'Верно! (+15 XP)' : 'Неверно. Прослушайте ещё раз и выберите правильный вариант.'
    }
  }

  const ok = normUser === normTarget
  return {
    is_correct: ok,
    is_almost_correct: false,
    similarity_percent: ok ? 100 : 0,
    typo_details: [],
    earned_xp: ok ? 15 : 0,
    correct_answer: targetRaw,
    explanation: props.question?.explanation || '',
    message: ok ? 'Идеально! (+15 XP)' : 'Неверно. Послушайте запись ещё раз и исправьте текст.'
  }
}

async function verifyAudioAnswer() {
  if (!userAnswer.value.trim() || isChecking.value) return
  isChecking.value = true
  emit('checking', true)

  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), 5000)

  try {
    const { data } = await apiClient.post(
      `/api/questions/${props.question.id}/check-audio`,
      {
        user_answer: userAnswer.value.trim(),
        preview: props.preview
      },
      {
        timeout: 5000,
        signal: controller.signal
      }
    )
    feedback.value = data
    emit('check', data)
  } catch (err) {
    console.warn('[ListeningQuiz] Сервер не ответил вовремя, используем локальную сверку:', err?.message || err)
    const fallback = evaluateListeningFallback(userAnswer.value)
    fallback.is_offline_fallback = true
    feedback.value = fallback
    emit('check', fallback)
  } finally {
    clearTimeout(timer)
    isChecking.value = false
    emit('checking', false)
  }
}

function handleEnterKey() {
  if (!props.disabled && !isChecking.value && !feedback.value && userAnswer.value.trim()) {
    verifyAudioAnswer()
  }
}

watch(
  () => props.question?.id,
  () => {
    userAnswer.value = ''
    feedback.value = null
    audioLoadFailed.value = false
    isPlaying.value = false
    if ('speechSynthesis' in window) window.speechSynthesis.cancel()
  }
)

onMounted(() => {
  if (!isComprehension.value) {
    setTimeout(() => inputRef.value?.focus?.(), 250)
  }
})

onUnmounted(() => {
  if ('speechSynthesis' in window) window.speechSynthesis.cancel()
})

defineExpose({
  verifyAudioAnswer,
  playAudio,
  getUserAnswer: () => userAnswer.value
})
</script>

<style scoped>
@keyframes audioWave {
  0%, 100% { height: 8px; }
  50% { height: 34px; }
}
.animate-audio-bar {
  animation: audioWave 0.75s ease-in-out infinite;
}
</style>
