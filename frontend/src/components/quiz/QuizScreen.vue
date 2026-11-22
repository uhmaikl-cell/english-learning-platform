<template>
  <div
    class="quiz-scene fixed inset-0 z-[70] flex flex-col overflow-hidden text-amber-50"
    role="dialog"
    aria-modal="true"
    :aria-label="`Испытание: ${lesson?.title || 'Урок'}`"
  >
    <!-- Верхний HUD с прогрессом -->
    <ProgressBar
      v-if="!finished"
      :current="currentIndex"
      :total="total"
      :lives="lives"
      :max-lives="5"
      :xp="sessionXp"
      :streak="playerStore.streakDays || 0"
      :errors="errorsCount"
      @exit="requestExit"
    />

    <!-- Рабочая область -->
    <main class="relative z-10 flex-1 overflow-y-auto overscroll-contain">
      <!-- Загрузка -->
      <div v-if="loading" class="mx-auto w-full max-w-3xl px-4 pb-44 pt-8 sm:px-6">
        <div class="loading-plaque rounded-3xl border border-amber-800/35 bg-black/25 p-6">
          <div class="mb-4 h-7 w-2/3 animate-pulse rounded-lg bg-amber-800/25"></div>
          <div class="mb-2 h-4 w-1/2 animate-pulse rounded bg-amber-800/15"></div>
          <div class="mt-8 space-y-3">
            <div class="h-16 animate-pulse rounded-2xl bg-amber-900/15"></div>
            <div class="h-16 animate-pulse rounded-2xl bg-amber-900/15"></div>
            <div class="h-16 animate-pulse rounded-2xl bg-amber-900/15"></div>
          </div>
          <p class="mt-6 text-center text-[11px] font-medium text-amber-200/40">
            Трактирщик раскладывает карты испытания...
          </p>
        </div>
      </div>

      <!-- Ошибка загрузки -->
      <div v-else-if="loadError" class="mx-auto flex w-full max-w-xl flex-col items-center px-4 pb-40 pt-14 text-center sm:px-6">
        <div class="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl border border-amber-700/50 bg-amber-950/60 text-3xl shadow-lg">
          🕯️
        </div>
        <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-200">Карты не найдены</h2>
        <p class="mt-2 max-w-md text-xs leading-relaxed text-amber-100/50">{{ loadError }}</p>
        <button
          type="button"
          class="mt-6 rounded-xl border border-amber-400/40 bg-amber-500/15 px-5 py-2.5 text-xs font-bold text-amber-200 transition hover:bg-amber-500/25 active:scale-95"
          @click="$emit('close')"
        >
          Вернуться к дорожке
        </button>
      </div>

      <!-- Итоги испытания -->
      <QuizSummary
        v-else-if="finished && summary"
        :summary="summary"
        :lesson="lesson"
        @continue="$emit('close')"
      />

      <!-- Карточка вопроса -->
      <div v-else-if="question" class="mx-auto w-full max-w-3xl px-3 pb-44 pt-2 sm:px-6 sm:pt-3">
        <!-- Метка типа, название урока и вход в грамматическую справку -->
        <div class="mb-2 flex items-center justify-between gap-2 px-1">
          <div class="flex min-w-0 items-center gap-1.5">
            <div class="inline-flex shrink-0 items-center gap-1.5 rounded-full border border-amber-500/30 bg-amber-950/55 px-2.5 py-1 text-[9px] font-black uppercase tracking-[0.16em] text-amber-300/85 shadow-[inset_0_1px_0_rgba(255,255,255,.05)] sm:text-[10px]">
              <span class="text-[11px]">{{ typeMeta.icon }}</span>
              <span>{{ typeMeta.label }}</span>
            </div>
            <button
              type="button"
              class="inline-flex shrink-0 items-center gap-1 rounded-full border border-sky-500/30 bg-sky-950/45 px-2 py-1 text-[9px] font-bold text-sky-200/85 transition hover:border-sky-400/60 hover:text-sky-100 active:scale-95 sm:text-[10px]"
              aria-label="Открыть грамматическую справку"
              @click="showGrammar = true"
            >
              <span aria-hidden="true">📖</span>
              <span class="hidden min-[380px]:inline">Теория</span>
            </button>
          </div>
          <span class="min-w-0 truncate text-[9px] font-semibold uppercase tracking-wider text-amber-200/35 sm:text-[10px]">
            {{ lesson?.level || 'A1' }} · {{ lesson?.title }}
          </span>
        </div>

        <Transition name="quiz-card" mode="out-in">
          <section :key="questionKey" class="question-plaque relative overflow-hidden rounded-3xl border border-amber-700/45 bg-[linear-gradient(180deg,rgba(40,24,13,.94)_0%,rgba(21,13,7,.97)_58%,rgba(12,7,4,.98)_100%)] px-4 py-5 shadow-[0_24px_60px_-18px_rgba(0,0,0,.95),0_0_30px_-12px_rgba(245,158,11,.25),inset_0_1px_0_rgba(255,255,255,.07)] sm:px-6 sm:py-6">
            <!-- Заголовок вопроса -->
            <div class="relative z-10 mb-4 sm:mb-5">
              <p class="mb-1.5 font-['Cinzel',serif] text-[9px] font-black uppercase tracking-[0.22em] text-amber-400/55">
                Вопрос {{ currentIndex + 1 }} из {{ total }}
              </p>
              <h1 class="break-words font-['Cinzel',serif] text-[17px] font-black leading-snug text-amber-50 drop-shadow-[0_2px_6px_rgba(0,0,0,.8)] [overflow-wrap:anywhere] sm:text-[21px]">
                {{ question.prompt }}
              </h1>
            </div>

            <div class="relative z-10">
              <!-- 1. Специализированный компонент аудирования (ListeningQuiz, День 16) -->
              <ListeningQuiz
                v-if="questionType === 'listening'"
                ref="listeningRef"
                :question="question"
                :disabled="Boolean(checkResult?.is_correct) || isChecking"
                @check="handleListeningResult"
              />

              <!-- 2. Выбор варианта (QuizChoice) -->
              <div v-else-if="isChoiceType" class="space-y-3">
                <QuizChoice
                  :options="arrayOptions"
                  :model-value="selectedAnswer"
                  :disabled="Boolean(checkResult?.is_correct) || isChecking"
                  :status="choiceStatus"
                  :correct-answer="correctAnswer"
                  @update:model-value="handleChoiceUpdate"
                />
              </div>

              <!-- 2. Сборка предложения -->
              <SentenceBuilder
                v-else-if="isBuilder"
                :options="arrayOptions"
                :model-value="builderWords"
                :disabled="Boolean(checkResult?.is_correct) || isChecking"
                :status="builderStatus"
                :reset-key="questionKey"
                @update:model-value="handleBuilderUpdate"
              />

              <!-- 3. Письменный ответ -->
              <div v-else-if="isSpelling" class="space-y-3">
                <div class="rune-answer-card relative overflow-hidden rounded-2xl border border-amber-700/50 bg-[linear-gradient(180deg,rgba(30,18,9,.92),rgba(13,8,4,.96))] px-4 py-4 shadow-[inset_0_2px_14px_rgba(0,0,0,.55)]">
                  <div class="flex items-start justify-between gap-3">
                    <div class="min-w-0">
                      <p class="text-[9px] font-black uppercase tracking-[0.2em] text-amber-400/55">Переведите на английский</p>
                      <p class="mt-1 break-words font-['Cinzel',serif] text-lg font-black text-amber-100 sm:text-xl">
                        «{{ question.russian_word || question.prompt }}»
                      </p>
                    </div>
                    <button
                      type="button"
                      class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-amber-600/45 bg-amber-950/60 text-base text-amber-200 transition hover:border-amber-400/70 hover:bg-amber-900/60 active:scale-95"
                      title="Прослушать подсказку произношения"
                      @click="speakPrompt(question.correct_answer || question.prompt, 0.85)"
                    >
                      🔊
                    </button>
                  </div>
                </div>

                <input
                  ref="answerInput"
                  v-model="selectedAnswer"
                  type="text"
                  inputmode="text"
                  autocomplete="off"
                  autocapitalize="off"
                  spellcheck="false"
                  class="spell-input w-full rounded-2xl border-2 border-amber-800/70 bg-black/45 px-4 py-3.5 text-base font-bold text-amber-50 outline-none transition placeholder:text-amber-200/25 focus:border-amber-400/80 focus:shadow-[0_0_0_1px_rgba(251,191,36,.28),0_0_22px_-6px_rgba(245,158,11,.45)] disabled:opacity-70"
                  placeholder="Введите ответ по-английски..."
                  :disabled="Boolean(checkResult?.is_correct) || isChecking"
                  @input="handleInput"
                  @keyup.enter="handleEnter"
                />
              </div>

              <!-- 4. Диалог с NPC -->
              <div v-else-if="isDialogue" class="space-y-3">
                <div class="flex items-start gap-3 rounded-2xl border border-amber-700/50 bg-[linear-gradient(180deg,rgba(32,19,10,.94),rgba(14,8,4,.97))] p-3 shadow-[inset_0_1px_0_rgba(255,255,255,.05)] sm:p-4">
                  <div class="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl border border-amber-300/50 bg-[radial-gradient(circle,#78350f_0%,#1c120c_100%)] text-2xl shadow-[0_0_16px_rgba(212,175,55,.25)] sm:h-14 sm:w-14 sm:text-3xl">
                    {{ question.npc_avatar || '🧙‍♂️' }}
                  </div>
                  <div class="min-w-0 flex-1">
                    <div class="flex items-start justify-between gap-2">
                      <p class="font-['Cinzel',serif] text-[10px] font-black uppercase tracking-wider text-amber-400 sm:text-xs">
                        {{ question.npc_name || 'Гримток (Трактирщик)' }}
                      </p>
                      <button
                        type="button"
                        class="shrink-0 rounded-lg border border-amber-700/50 bg-amber-950/55 px-2 py-1 text-[9px] font-bold text-amber-300/80 transition hover:border-amber-400/60 hover:text-amber-100 active:scale-95"
                        @click="speakPrompt(question.npc_speech || question.prompt, 1)"
                      >
                        🔊 Озвучить
                      </button>
                    </div>
                    <p class="mt-1 break-words text-sm font-semibold italic leading-relaxed text-amber-100/90 [overflow-wrap:anywhere] sm:text-base">
                      «{{ question.npc_speech || question.prompt }}»
                    </p>
                  </div>
                </div>

                <QuizChoice
                  v-if="hasDialogueOptions"
                  :options="arrayOptions"
                  :model-value="selectedAnswer"
                  :disabled="Boolean(checkResult?.is_correct) || isChecking"
                  :status="choiceStatus"
                  :correct-answer="correctAnswer"
                  layout="single"
                  @update:model-value="handleChoiceUpdate"
                />

                <input
                  v-else
                  ref="answerInput"
                  v-model="selectedAnswer"
                  type="text"
                  autocomplete="off"
                  autocapitalize="off"
                  spellcheck="false"
                  class="spell-input w-full rounded-2xl border-2 border-amber-800/70 bg-black/45 px-4 py-3.5 text-base font-bold text-amber-50 outline-none transition placeholder:text-amber-200/25 focus:border-amber-400/80 focus:shadow-[0_0_0_1px_rgba(251,191,36,.28),0_0_22px_-6px_rgba(245,158,11,.45)] disabled:opacity-70"
                  placeholder="Введите ответную реплику на английском..."
                  :disabled="Boolean(checkResult?.is_correct) || isChecking"
                  @input="handleInput"
                  @keyup.enter="handleEnter"
                />
              </div>

              <!-- 5. Соединение терминологических пар -->
              <WordMatch
                v-else-if="isMatch"
                :entries="matchEntries"
                :model-value="matchPairs"
                :disabled="Boolean(checkResult?.is_correct) || isChecking"
                :status="choiceStatus"
                :correct-answer="matchReference"
                :reset-key="questionKey"
                :seed="questionKey"
                @update:model-value="handleMatchUpdate"
                @paired="playSound('pair')"
                @unpaired="playSound('pop')"
              />
            </div>

            <!-- Подсказка -->
            <div
              v-if="question.hint"
              class="relative z-10 mt-4 flex items-start gap-2 rounded-xl border-l-2 border-amber-400/60 bg-amber-950/35 px-3 py-2.5 text-[10px] leading-relaxed text-amber-100/55 sm:text-xs"
            >
              <span class="shrink-0">💡</span>
              <span class="break-words [overflow-wrap:anywhere]">{{ question.hint }}</span>
            </div>
          </section>
        </Transition>

        <!-- Общая подсказка по механике -->
        <p class="mx-auto mt-3 max-w-lg px-2 text-center text-[10px] leading-relaxed text-amber-200/30 sm:text-[11px]">
          {{ hintText }}
        </p>
      </div>
    </main>

    <!-- Нижний блок обратной связи (Bottom Sheet) -->
    <FeedbackBottomSheet
      v-if="!finished && !loading && !loadError && question"
      ref="feedbackSheet"
      :state="feedbackState"
      :title="feedbackTitle"
      :text="feedbackText"
      :action-label="primaryLabel"
      :action-icon="primaryIcon"
      :disabled="primaryDisabled"
      :loading="isChecking"
      :xp="Number(checkResult?.earned_xp || 0)"
      :correct-answer="feedbackState === 'wrong' ? correctAnswer : ''"
      @action="primaryAction"
    />

    <!-- Подтверждение выхода -->
    <Transition name="confirm-fade">
      <div
        v-if="showExitConfirm"
        class="fixed inset-0 z-[90] flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
        @click.self="showExitConfirm = false"
      >
        <div class="w-full max-w-sm overflow-hidden rounded-3xl border border-amber-500/45 bg-[linear-gradient(180deg,#24160c,#0d0704)] p-5 text-center shadow-[0_30px_80px_rgba(0,0,0,.95),0_0_30px_-8px_rgba(245,158,11,.3)]">
          <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-2xl border border-amber-500/40 bg-amber-950/60 text-2xl">
            🚪
          </div>
          <h3 class="font-['Cinzel',serif] text-base font-black text-amber-100">Покинуть испытание?</h3>
          <p class="mt-1.5 text-[11px] leading-relaxed text-amber-100/50">
            Прогресс текущей карты не будет засчитан. Вы сможете вернуться к уроку с дорожки.
          </p>
          <div class="mt-5 flex gap-2.5">
            <button
              type="button"
              class="flex-1 rounded-xl border border-amber-700/50 bg-amber-950/45 px-3 py-2.5 text-[11px] font-bold text-amber-200/80 transition hover:border-amber-500/60 hover:text-amber-100 active:scale-95"
              @click="showExitConfirm = false"
            >
              Продолжить бой
            </button>
            <button
              type="button"
              class="flex-1 rounded-xl border border-red-400/50 bg-red-950/60 px-3 py-2.5 text-[11px] font-black text-red-200 transition hover:bg-red-900/70 active:scale-95"
              @click="confirmExit"
            >
              Покинуть
            </button>
          </div>
        </div>
      </div>
    </Transition>

    <!-- Модальное окно теоретической грамматической справки -->
    <GrammarModal
      :open="showGrammar"
      :note="grammarNote"
      @close="showGrammar = false"
    />

    <!-- Модальное окно: Жизни исчерпаны (День 17) -->
    <OutOfLivesModal
      :open="lives <= 0"
      @exit="$emit('close')"
      @refilled="handleLivesRefilled"
    />
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue'
import apiClient from '../../api/axios'
import { lessonsData } from '../../data/lessonsData'
import { usePlayerStore } from '../../stores/player'
import { useSound } from '../../composables/useSound'
import { resolveGrammarNote } from '../../data/grammarNotes'
import ProgressBar from './ProgressBar.vue'
import QuizChoice from './QuizChoice.vue'
import SentenceBuilder from './SentenceBuilder.vue'
import WordMatch from './WordMatch.vue'
import ListeningQuiz from './ListeningQuiz.vue'
import OutOfLivesModal from './OutOfLivesModal.vue'
import GrammarModal from './GrammarModal.vue'
import FeedbackBottomSheet from './FeedbackBottomSheet.vue'
import QuizSummary from './QuizSummary.vue'

const props = defineProps({
  lesson: { type: Object, required: true }
})

const emit = defineEmits(['close', 'completed'])

const playerStore = usePlayerStore()
const { playSound, speakText } = useSound()

const loading = ref(true)
const loadError = ref('')
const questions = ref([])
const lessonMeta = ref(null)
const currentIndex = ref(0)
const selectedAnswer = ref('')
const builderWords = ref([])
const checkResult = ref(null)
const isChecking = ref(false)
const errorsCount = ref(0)
const lives = ref(Number(playerStore.lives ?? 5))
const sessionXp = ref(0)
const finished = ref(false)
const summary = ref(null)
const showExitConfirm = ref(false)
const networkError = ref(false)

const answerInput = ref(null)
const listeningRef = ref(null)
const feedbackSheet = ref(null)
const showGrammar = ref(false)

const matchPairs = ref([])

function handleListeningResult(res) {
  checkResult.value = res
  if (res.is_correct) {
    sessionXp.value += Number(res.earned_xp || 15)
    playerStore.addXp(Number(res.earned_xp || 15))
    playSound('correct')
  } else {
    errorsCount.value++
    lives.value = Math.max(0, lives.value - 1)
    playerStore.setLives(lives.value)
    playSound('wrong')
  }
}

function handleLivesRefilled(data) {
  if (data?.lives !== undefined) {
    lives.value = data.lives
    playerStore.setLives(data.lives)
  }
}

let previousOverflow = ''

const question = computed(() => questions.value[currentIndex.value] || null)
const total = computed(() => questions.value.length || 1)
const questionKey = computed(() => question.value?.id ?? `question-${currentIndex.value}`)
const questionType = computed(() => String(question.value?.question_type || 'choice').toLowerCase())
const isChoiceType = computed(() => ['choice'].includes(questionType.value))
const isDialogue = computed(() => questionType.value === 'dialogue')
const isBuilder = computed(() => questionType.value === 'builder')
const isMatch = computed(() => questionType.value === 'match')
const isSpelling = computed(() => ['spelling', 'writing'].includes(questionType.value))

const arrayOptions = computed(() => {
  const raw = question.value?.options
  if (Array.isArray(raw)) return raw.map((option) => String(option))
  return []
})

const hasDialogueOptions = computed(() => isDialogue.value && arrayOptions.value.length > 0)

const matchEntries = computed(() => {
  const raw = question.value?.options
  if (!raw || Array.isArray(raw) || typeof raw !== 'object') return []
  return Object.entries(raw).map(([key, value]) => ({ key: String(key), value: String(value) }))
})

const correctAnswer = computed(() => {
  return String(checkResult.value?.correct_answer || question.value?.correct_answer || '')
})

const choiceStatus = computed(() => {
  if (!checkResult.value) return ''
  return checkResult.value.is_correct ? 'correct' : 'wrong'
})

// Эталон для пар: сервер может не вернуть correct_answer, поэтому
// при отсутствии подсказки собираем эталон из самих options.
const matchReference = computed(() => {
  if (correctAnswer.value) return correctAnswer.value
  if (!isMatch.value) return ''
  return matchEntries.value.map((entry) => `${entry.key}:${entry.value}`).join(', ')
})

const builderStatus = computed(() => choiceStatus.value)

const canCheck = computed(() => {
  if (!question.value || isChecking.value || finished.value) return false
  if (checkResult.value?.is_correct) return false
  if (questionType.value === 'listening') {
    return Boolean(listeningRef.value?.getUserAnswer?.()?.trim()) || selectedAnswer.value.trim().length > 0
  }
  if (isBuilder.value) return builderWords.value.length > 0
  if (isMatch.value) {
    return matchEntries.value.length > 0 && matchPairs.value.length === matchEntries.value.length
  }
  return selectedAnswer.value.trim().length > 0
})

const currentAnswer = computed(() => {
  if (questionType.value === 'listening' && listeningRef.value?.getUserAnswer?.()) {
    return listeningRef.value.getUserAnswer().trim()
  }
  if (isBuilder.value) return builderWords.value.join(' ')
  if (isMatch.value) {
    return matchPairs.value.map((pair) => `${pair.key}:${pair.value}`).join(', ')
  }
  return selectedAnswer.value
})

const typeMeta = computed(() => {
  const map = {
    choice: { icon: '🎯', label: 'Выбор ответа' },
    listening: { icon: '🎧', label: 'Аудирование' },
    builder: { icon: '🧩', label: 'Сборка предложения' },
    match: { icon: '🔗', label: 'Соединение пар' },
    spelling: { icon: '✍️', label: 'Письменный ответ' },
    writing: { icon: '✍️', label: 'Письменный ответ' },
    dialogue: { icon: '💬', label: 'Диалог в таверне' }
  }
  return map[questionType.value] || { icon: '📜', label: 'Задание' }
})

const hintText = computed(() => {
  if (isBuilder.value) return 'Собирайте фразу в любом порядке: нажимайте на слова или перетаскивайте их. Длинные токены переносятся автоматически.'
  if (isMatch.value) return 'Соединяйте пары без спешки: сначала слово, затем перевод. Ошибочную пару можно разорвать повторным нажатием.'
  if (isDialogue.value) return 'Выберите реплику или введите собственный ответ — трактирщик оценит вашу речь.'
  if (questionType.value === 'listening') return 'Прослушайте запись и выберите подходящий перевод. Можно включить замедленное воспроизведение.'
  if (isSpelling.value) return 'Введите ответ по-английски. Регистр и лишние пробелы не важны, но орфография — важна.'
  return 'Выберите один вариант ответа. После проверки верный ответ подсветится зелёным.'
})

const feedbackState = computed(() => {
  if (isChecking.value) return 'checking'
  if (!checkResult.value) return 'idle'
  if (checkResult.value.is_network_error) return 'network'
  return checkResult.value.is_correct ? 'correct' : 'wrong'
})

const grammarNote = computed(() => resolveGrammarNote(question.value, questionType.value))

const feedbackTitle = computed(() => {
  if (isChecking.value) return 'Трактирщик проверяет карту...'
  if (!checkResult.value) return 'Готовы открыть карту?'
  if (checkResult.value.is_network_error) return 'Связь с гильдией прервана'
  if (checkResult.value.is_correct) return 'Верно! Заклинание сработало'
  return 'Ошибка! Потеряно сердце'
})

const feedbackText = computed(() => {
  if (isChecking.value) return 'Секунда, сверяем ответ с древними свитками.'
  if (!checkResult.value) return hintText.value
  return checkResult.value.message || (checkResult.value.is_correct ? 'Отличная работа. Можно двигаться дальше.' : 'Попробуйте ещё раз.')
})

const primaryLabel = computed(() => {
  if (isChecking.value) return 'Проверяем...'
  if (!checkResult.value) return 'Проверить ответ'
  if (checkResult.value.is_network_error) return 'Повторить проверку'
  if (!checkResult.value.is_correct) return 'Исправить ответ'
  return currentIndex.value < total.value - 1 ? 'Следующее задание' : 'Завершить испытание'
})

const primaryIcon = computed(() => {
  if (!checkResult.value) return '⚜'
  if (checkResult.value.is_network_error) return '↻'
  if (!checkResult.value.is_correct) return '↺'
  return currentIndex.value < total.value - 1 ? '➔' : '🏆'
})

const primaryDisabled = computed(() => {
  if (isChecking.value) return true
  if (!checkResult.value) return !canCheck.value
  return false
})

function normalizeOptions(raw) {
  if (Array.isArray(raw)) return raw.map((option) => String(option))
  if (typeof raw === 'string') {
    try {
      const parsed = JSON.parse(raw)
      if (Array.isArray(parsed)) return parsed.map((option) => String(option))
      if (parsed && typeof parsed === 'object') return parsed
    } catch (e) {
      return raw.split(',').map((part) => part.trim()).filter(Boolean)
    }
  }
  if (raw && typeof raw === 'object') return raw
  return []
}

function normalizeQuestion(rawQuestion) {
  return {
    ...rawQuestion,
    prompt: String(rawQuestion.prompt || ''),
    question_type: String(rawQuestion.question_type || rawQuestion.type || 'choice').toLowerCase(),
    options: normalizeOptions(rawQuestion.options ?? rawQuestion.options_json),
    correct_answer: rawQuestion.correct_answer ?? rawQuestion.correctAnswer ?? null
  }
}

function fallbackQuestions() {
  const level = props.lesson?.level || 'A1'
  const orderIndex = Number(props.lesson?.order_index || 1)
  const curated = lessonsData.find(
    (lesson) => lesson.level === level && Number(lesson.order_index) === orderIndex
  )

  if (Array.isArray(curated?.questions) && curated.questions.length) return curated.questions
  if (Array.isArray(props.lesson?.questions) && props.lesson.questions.length) return props.lesson.questions

  return []
}

async function loadQuestions() {
  loading.value = true
  loadError.value = ''

  let serverQuestions = []
  try {
    const { data } = await apiClient.get(`/api/lessons/${props.lesson.id}/study`, { timeout: 8000 })
    lessonMeta.value = data || null
    if (Array.isArray(data?.questions)) {
      serverQuestions = data.questions.filter((item) => item && item.prompt)
    }
  } catch (error) {
    console.warn('[QuizScreen] Study endpoint unavailable, using curated fallback:', error?.message || error)
  }

  const source = serverQuestions.length ? serverQuestions : fallbackQuestions()
  questions.value = source.map(normalizeQuestion)
  loading.value = false

  if (!questions.value.length) {
    loadError.value = 'Для этой карточки пока нет упражнений. Завершите предыдущие этапы или обновите дорожку.'
    return
  }

  currentIndex.value = 0
  resetForQuestion()
}

function resetForQuestion() {
  selectedAnswer.value = ''
  builderWords.value = []
  checkResult.value = null
  isChecking.value = false
  networkError.value = false
  matchPairs.value = []

  nextTick(() => {
    if (isSpelling.value || (isDialogue.value && !hasDialogueOptions.value)) {
      answerInput.value?.focus?.()
    }
  })
}

function handleChoiceUpdate(value) {
  if (isChecking.value) return
  selectedAnswer.value = value
  networkError.value = false
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
  playSound('select')
}

function handleMatchUpdate(pairs) {
  if (isChecking.value) return
  matchPairs.value = Array.isArray(pairs) ? pairs : []
  clearWrongResult()
}

function handleBuilderUpdate(words) {
  builderWords.value = Array.isArray(words) ? words : []
  networkError.value = false
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
}

function handleInput() {
  networkError.value = false
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
}

function handleEnter() {
  if (checkResult.value?.is_correct) {
    nextQuestion()
  } else if (checkResult.value && !checkResult.value.is_correct) {
    retryQuestion()
  } else if (canCheck.value) {
    submitAnswer()
  }
}

function speakPrompt(text, rate = 1) {
  const phrase = text || question.value?.prompt || ''
  if (!phrase) return
  speakText(phrase, rate)
}

function getCorrectAnswer(q) {
  if (!q) return ''
  if (q.correct_answer) return String(q.correct_answer)

  if (String(q.question_type).toLowerCase() === 'match' && q.options && typeof q.options === 'object' && !Array.isArray(q.options)) {
    return Object.entries(q.options)
      .map(([key, value]) => `${key}:${value}`)
      .join(', ')
  }

  return ''
}

function normalizeText(value) {
  return String(value ?? '')
    .normalize('NFKC')
    .replace(/[«»""'`]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase()
}

function cleanSentence(value) {
  return normalizeText(value)
    .replace(/[^\p{L}\p{N}\s]/gu, '')
    .replace(/\s+/g, ' ')
    .trim()
}

function parseMatchSet(value) {
  return new Set(
    String(value ?? '')
      .split(',')
      .map((pair) => pair.trim())
      .filter(Boolean)
      .map((pair) => normalizeText(pair))
  )
}

function setsEqual(first, second) {
  if (first.size !== second.size) return false
  for (const item of first) {
    if (!second.has(item)) return false
  }
  return true
}

function compareAnswer(q, answer) {
  const correct = getCorrectAnswer(q)
  if (!correct) return false

  const type = String(q.question_type).toLowerCase()

  if (type === 'builder') {
    return cleanSentence(answer) === cleanSentence(correct)
  }

  if (type === 'match') {
    return setsEqual(parseMatchSet(answer), parseMatchSet(correct))
  }

  return normalizeText(answer) === normalizeText(correct)
}

function localCheckResult(answer) {
  const q = question.value
  const correct = getCorrectAnswer(q)
  const isCorrect = compareAnswer(q, answer)

  return {
    is_correct: isCorrect,
    earned_xp: isCorrect ? 15 : 0,
    correct_answer: correct,
    message: isCorrect
      ? 'Верно! Заклинание сработало. +15 XP'
      : `Неверно. Эталон: «${correct || '—'}». Потеряно 1 ❤️`
  }
}

async function submitAnswer() {
  if (!canCheck.value || isChecking.value) return

  if (questionType.value === 'listening' && listeningRef.value?.verifyAudioAnswer) {
    await listeningRef.value.verifyAudioAnswer()
    return
  }

  isChecking.value = true
  networkError.value = false

  const q = question.value
  const answer = currentAnswer.value
  // Для пар «слово → перевод» эталон выводится прямо из options,
  // поэтому проверка работает и без обращения к серверу.
  const requiresServer = Boolean(q?.id) && !getCorrectAnswer(q)
  let result = null

  if (requiresServer) {
    try {
      const { data } = await apiClient.post(
        `/api/lessons/${props.lesson.id}/check-answer`,
        { question_id: q.id, user_answer: answer },
        { timeout: 8000 }
      )

      result = {
        is_correct: Boolean(data?.is_correct),
        earned_xp: Number(data?.earned_xp ?? 0),
        correct_answer: data?.correct_answer || '',
        message: data?.message || ''
      }

      if (typeof data?.lives_left === 'number') {
        lives.value = data.lives_left
        playerStore.setLives(data.lives_left)
      }
    } catch (error) {
      console.warn('[QuizScreen] check-answer unavailable:', error?.message || error)
      networkError.value = true
      result = {
        is_correct: false,
        is_network_error: true,
        message: 'Сервер проверки недоступен. Жизнь не списана — проверьте соединение и попробуйте ещё раз.'
      }
    }
  } else {
    result = localCheckResult(answer)
  }

  if (!result.is_network_error) {
    if (result.is_correct) {
      sessionXp.value += Number(result.earned_xp ?? 15)
      playSound('correct')
    } else {
      errorsCount.value += 1
      if (!requiresServer) {
        lives.value = Math.max(0, lives.value - 1)
        playerStore.setLives(lives.value)
      }
      playSound('wrong')
    }
  }

  checkResult.value = result
  isChecking.value = false

  if (result.is_correct) {
    nextTick(() => feedbackSheet.value?.focusAction?.())
  }
}

function retryQuestion() {
  if (checkResult.value?.is_correct) return
  const wasNetworkError = checkResult.value?.is_network_error
  checkResult.value = null
  networkError.value = false
  if (!wasNetworkError && (isChoiceType.value || hasDialogueOptions.value)) {
    selectedAnswer.value = ''
  }
}

function nextQuestion() {
  if (!checkResult.value?.is_correct) return

  if (currentIndex.value < questions.value.length - 1) {
    currentIndex.value += 1
    resetForQuestion()
    return
  }

  finishLesson()
}

async function finishLesson() {
  finished.value = true

  const baseXp = 100
  const penaltyXp = Math.min(100, errorsCount.value * 10)
  const localEarnedXp = Math.max(20, baseXp - penaltyXp)

  let serverSummary = null
  try {
    const { data } = await apiClient.post(
      `/api/lessons/${props.lesson.id}/complete`,
      { errors_count: errorsCount.value },
      { timeout: 8000 }
    )
    serverSummary = data

    if (typeof data?.total_xp === 'number') playerStore.setXp(data.total_xp)
    if (typeof data?.streak_days === 'number') playerStore.setStreak(data.streak_days)
    playerStore.setLives(lives.value)
  } catch (error) {
    console.warn('[QuizScreen] complete endpoint unavailable, local summary used:', error?.message || error)
  }

  const earnedXp = Number(serverSummary?.earned_xp ?? localEarnedXp)

  summary.value = {
    baseXp,
    penaltyXp,
    earnedXp,
    totalXp: Number(serverSummary?.total_xp ?? (Number(playerStore.xp || 0) + earnedXp)),
    streakDays: Number(serverSummary?.streak_days ?? playerStore.streakDays ?? 0),
    lives: lives.value,
    maxLives: 5,
    errorsCount: errorsCount.value,
    newAchievements: Array.isArray(serverSummary?.new_achievements) ? serverSummary.new_achievements : [],
    isRepeated: Boolean(serverSummary?.is_repeated),
    message: serverSummary?.message || (serverSummary ? '' : 'Сводка рассчитана локально: сервер завершения урока недоступен.')
  }

  playSound('fanfare')
  emit('completed', summary.value)
}

function requestExit() {
  if (finished.value) {
    emit('close')
    return
  }
  showExitConfirm.value = true
}

function confirmExit() {
  showExitConfirm.value = false
  emit('close')
}

function primaryAction() {
  if (isChecking.value) return
  if (!checkResult.value) {
    submitAnswer()
    return
  }
  if (!checkResult.value.is_correct) {
    retryQuestion()
    return
  }
  nextQuestion()
}

function clearWrongResult() {
  networkError.value = false
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
}

function onKeydown(event) {
  if (showExitConfirm.value) {
    if (event.key === 'Escape') {
      event.preventDefault()
      showExitConfirm.value = false
    }
    return
  }

  if (loading.value || finished.value || !question.value) return

  const tagName = String(event.target?.tagName || '').toUpperCase()
  if (['INPUT', 'TEXTAREA'].includes(tagName) && event.key === 'Enter') return

  if (event.key === 'Escape') {
    event.preventDefault()
    requestExit()
    return
  }

  if (event.key === 'Enter') {
    event.preventDefault()
    if (checkResult.value?.is_correct) nextQuestion()
    else if (checkResult.value && !checkResult.value.is_correct) retryQuestion()
    else if (canCheck.value) submitAnswer()
    return
  }

  if ((isChoiceType.value || hasDialogueOptions.value) && /^[1-9]$/.test(event.key)) {
    const index = Number(event.key) - 1
    const option = arrayOptions.value[index]
    if (option !== undefined) handleChoiceUpdate(option)
  }
}

onMounted(() => {
  previousOverflow = document.body.style.overflow
  document.body.style.overflow = 'hidden'
  window.addEventListener('keydown', onKeydown)
  loadQuestions()
})

onUnmounted(() => {
  document.body.style.overflow = previousOverflow
  window.removeEventListener('keydown', onKeydown)
})
</script>

<style scoped>
.quiz-scene {
  background-color: #070403;
  background-image:
    linear-gradient(180deg, rgba(7, 4, 1, 0.82) 0%, rgba(9, 5, 2, 0.72) 42%, rgba(4, 2, 1, 0.94) 100%),
    url('/tavern_bg.jpg');
  background-position: center;
  background-size: cover;
  isolation: isolate;
}

.quiz-scene::before {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background:
    radial-gradient(ellipse at 50% 12%, rgba(245, 158, 11, 0.14) 0%, transparent 52%),
    radial-gradient(ellipse at 50% 100%, rgba(0, 0, 0, 0.6) 0%, transparent 70%),
    repeating-linear-gradient(
      90deg,
      rgba(255, 255, 255, 0.012) 0px,
      rgba(255, 255, 255, 0.012) 1px,
      transparent 1px,
      transparent 7px
    );
}

.quiz-scene::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  box-shadow: inset 0 0 160px 40px rgba(0, 0, 0, 0.72);
}

.question-plaque::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
  pointer-events: none;
  background:
    radial-gradient(circle at 50% 0%, rgba(255, 255, 255, 0.07), transparent 38%),
    repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.016) 0px,
      rgba(255, 255, 255, 0.016) 1px,
      transparent 1px,
      transparent 5px
    );
}

.question-plaque::after {
  content: '';
  position: absolute;
  left: 12%;
  right: 12%;
  top: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(253, 230, 138, 0.35), transparent);
  pointer-events: none;
}

.spell-input::selection {
  background: rgba(245, 158, 11, 0.35);
}

.quiz-card-enter-active,
.quiz-card-leave-active {
  transition: opacity 0.2s ease, transform 0.24s cubic-bezier(0.16, 1, 0.3, 1);
}

.quiz-card-enter-from {
  opacity: 0;
  transform: translateY(14px) scale(0.985);
}

.quiz-card-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.99);
}

.confirm-fade-enter-active,
.confirm-fade-leave-active {
  transition: opacity 0.2s ease;
}

.confirm-fade-enter-from,
.confirm-fade-leave-to {
  opacity: 0;
}

.loading-plaque {
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04);
}

@media (prefers-reduced-motion: reduce) {
  .quiz-card-enter-active,
  .quiz-card-leave-active,
  .confirm-fade-enter-active,
  .confirm-fade-leave-active {
    transition-duration: 0.01ms !important;
  }
}
</style>
