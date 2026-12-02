<template>
  <div
    class="quiz-scene fixed inset-0 z-[70] flex flex-col overflow-hidden text-amber-50"
    role="dialog"
    aria-modal="true"
    :aria-label="`Испытание: ${lesson?.title || 'Урок'}`"
  >
    <!-- Верхняя полоса предпросмотра для преподавателя -->
    <div
      v-if="preview"
      class="relative z-40 flex items-center justify-center gap-2 border-b border-purple-400/40 bg-purple-950/90 px-4 py-1.5 text-[11px] font-bold text-purple-200"
    >
      <span>👁️</span>
      <span>Режим предпросмотра («Глазами ученика») — жизни и статистика не изменяются</span>
    </div>

    <!-- Верхний игровой HUD с прогрессом, комбо и жизнями -->
    <ProgressBar
      v-if="!finished"
      :current="currentIndex"
      :total="total"
      :lives="lives"
      :max-lives="5"
      :xp="sessionXp"
      :combo="combo"
      :streak="playerStore.streakDays || 0"
      :errors="errorsCount"
      @exit="requestExit"
    />

    <!-- Рабочая область -->
    <main class="relative z-10 flex flex-1 flex-col overflow-y-auto overscroll-contain">
      <!-- Загрузка -->
      <div v-if="loading" class="mx-auto w-full max-w-[1480px] px-3 pb-40 pt-8 sm:px-6 lg:px-10">
        <div class="rounded-3xl border border-amber-700/45 bg-black/40 p-6 sm:p-8">
          <div class="mb-4 h-7 w-2/3 animate-pulse rounded-lg bg-amber-800/30"></div>
          <div class="mb-2 h-4 w-1/2 animate-pulse rounded bg-amber-800/20"></div>
          <div class="mt-8 space-y-3">
            <div class="h-16 animate-pulse rounded-2xl bg-amber-900/20"></div>
            <div class="h-16 animate-pulse rounded-2xl bg-amber-900/20"></div>
            <div class="h-16 animate-pulse rounded-2xl bg-amber-900/20"></div>
          </div>
          <p class="mt-6 text-center text-xs font-medium text-amber-200/50">
            Гримток достаёт колоду с сервера...
          </p>
        </div>
      </div>

      <!-- Ошибка загрузки -->
      <div v-else-if="loadError" class="mx-auto flex w-full max-w-xl flex-col items-center px-4 pb-40 pt-14 text-center sm:px-6">
        <div class="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl border border-amber-700/50 bg-amber-950/60 text-3xl shadow-lg">
          🕯️
        </div>
        <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-200">Карты не найдены</h2>
        <p class="mt-2 max-w-md text-xs leading-relaxed text-amber-100/60">{{ loadError }}</p>
        <button
          type="button"
          class="mt-6 rounded-xl border border-amber-400/50 bg-amber-500/20 px-5 py-2.5 text-xs font-bold text-amber-200 transition hover:bg-amber-500/30 active:scale-95"
          @click="$emit('close')"
        >
          Вернуться назад
        </button>
      </div>

      <!-- Единый экран итогов (LessonSummary.vue) -->
      <LessonSummary
        v-else-if="finished && summary"
        :summary="summary"
        :lesson="lessonMeta || lesson"
        :is-preview="preview"
        @continue="$emit('close')"
      />

      <!-- ═════════════════════════════════════════════════════════════
           ПОЛНОЭКРАННАЯ ИГРОВАЯ РАМКА + ГОБЛИН-НАСТАВНИК ГРИМТОК
           ═════════════════════════════════════════════════════════════ -->
      <div v-else-if="question" class="mx-auto flex w-full max-w-[1480px] flex-1 flex-col px-3 pb-36 pt-2 sm:px-6 lg:px-10 sm:pb-40 sm:pt-3">
        <!-- Верхняя плашка над рамкой: тема и кнопка теории -->
        <div class="mb-2.5 flex flex-wrap items-center justify-between gap-2 px-1">
          <div class="flex min-w-0 items-center gap-2">
            <span class="inline-flex shrink-0 items-center gap-1.5 rounded-full border border-amber-500/35 bg-amber-950/65 px-3 py-1 text-[10px] font-black uppercase tracking-[0.14em] text-amber-300 sm:text-xs">
              <span>{{ typeMeta.icon }}</span>
              <span>{{ typeMeta.label }}</span>
            </span>
            <button
              type="button"
              class="inline-flex shrink-0 items-center gap-1.5 rounded-full border border-sky-400/35 bg-sky-950/50 px-3 py-1 text-[10px] font-bold text-sky-200 transition hover:border-sky-300 hover:bg-sky-900/60 active:scale-95 sm:text-xs"
              aria-label="Открыть грамматическую справку"
              @click="showGrammar = true"
            >
              <span>📖</span>
              <span>Теория</span>
            </button>
          </div>

          <span class="min-w-0 max-w-full truncate text-[10px] font-bold uppercase tracking-wider text-amber-200/60 sm:max-w-[380px] sm:text-xs">
            {{ lessonMeta?.level || lesson?.level || 'A1' }} · {{ lessonMeta?.title || lesson?.title }}
          </span>
        </div>

        <Transition name="quiz-card" mode="out-in">
          <section
            :key="questionKey"
            class="duolingo-tavern-frame relative flex flex-1 flex-col overflow-hidden rounded-[28px] border-2 bg-[linear-gradient(180deg,rgba(44,27,15,0.96)_0%,rgba(24,14,8,0.98)_55%,rgba(12,7,4,0.99)_100%)] px-4 py-4 shadow-[0_26px_70px_-16px_rgba(0,0,0,0.95),inset_0_1px_0_rgba(255,255,255,0.08)] transition-all duration-300 sm:px-7 sm:py-6 lg:px-10 lg:py-8"
            :class="frameGlowClass"
          >
            <!-- Угловые декоративные заклепки рамки -->
            <span class="frame-rivet left-3 top-3" aria-hidden="true"></span>
            <span class="frame-rivet right-3 top-3" aria-hidden="true"></span>
            <span class="frame-rivet bottom-3 left-3" aria-hidden="true"></span>
            <span class="frame-rivet bottom-3 right-3" aria-hidden="true"></span>

            <!-- Адаптивная сетка: слева/сверху полный гоблин без рамки, справа облачко речи и задание -->
            <div class="relative z-10 grid flex-1 grid-cols-[92px_minmax(0,1fr)] items-start gap-x-3.5 gap-y-4 sm:grid-cols-[128px_minmax(0,1fr)] sm:gap-x-5 sm:gap-y-5 lg:grid-cols-[230px_minmax(0,1fr)] lg:grid-rows-[auto_1fr] lg:gap-x-8 xl:grid-cols-[270px_minmax(0,1fr)]">
              <!-- Гримток во весь рост (прозрачный спрайт без кружка и фона) -->
              <div
                class="goblin-stage col-start-1 row-start-1 flex items-center justify-center self-center lg:row-span-2 lg:h-full lg:items-end"
                :class="`goblin-anim-${goblinMood}`"
              >
                <img
                  :src="goblinPortraitSrc"
                  alt="Гримток"
                  class="h-28 w-auto select-none object-contain drop-shadow-[0_14px_26px_rgba(0,0,0,0.88)] sm:h-36 lg:h-[300px] xl:h-[340px]"
                  draggable="false"
                />
              </div>

              <!-- Диалоговое облачко Гримтока (увеличенный шрифт, без лишних сердечек/звёзд) -->
              <div class="speech-bubble col-start-2 row-start-1 min-w-0 self-center rounded-2xl border border-amber-500/35 bg-[linear-gradient(180deg,rgba(46,28,14,0.88),rgba(24,14,7,0.94))] px-4 py-3.5 shadow-[inset_0_1px_0_rgba(255,255,255,0.08)] sm:px-6 sm:py-4">
                <div class="mb-1.5 flex items-center gap-2">
                  <span class="font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-300 sm:text-sm">
                    Гримток · Наставник
                  </span>
                </div>
                <p class="break-words text-[15px] font-semibold leading-relaxed text-amber-50 [overflow-wrap:anywhere] sm:text-lg xl:text-xl">
                  {{ goblinSpeech }}
                </p>
              </div>

              <!-- Основная область задания (растянута по высоте и ширине) -->
              <div class="col-span-2 flex min-w-0 flex-col justify-start lg:col-span-1 lg:col-start-2 lg:row-start-2">
                <!-- ═══ ФОРМУЛИРОВКА ЗАДАНИЯ ═══ -->
                <div class="mb-5 sm:mb-6">
                  <p class="mb-1.5 font-['Cinzel',serif] text-[10px] font-black uppercase tracking-[0.22em] text-amber-400/65 sm:text-xs">
                    Задание {{ currentIndex + 1 }} из {{ total }}
                  </p>
                  <h1 class="break-words font-['Cinzel',serif] text-lg font-black leading-snug text-amber-50 drop-shadow-[0_2px_6px_rgba(0,0,0,.8)] [overflow-wrap:anywhere] sm:text-2xl xl:text-[26px]">
                    {{ question.prompt }}
                  </h1>
                </div>

                <!-- ═══ ИГРОВАЯ МЕХАНИКА (6 ТИПОВ) ═══ -->
                <div class="flex flex-1 flex-col justify-center">
                  <!-- 1. LISTENING (Аудирование + SpeechSynthesis fallback + 0.75x + comprehension) -->
                  <ListeningQuiz
                    v-if="questionType === 'listening'"
                    ref="listeningRef"
                    :question="question"
                    :preview="preview"
                    :disabled="Boolean(checkResult?.is_correct) || isChecking"
                    @answer-change="handleListeningAnswerChange"
                    @checking="handleListeningChecking"
                    @check="handleListeningResult"
                  />

                  <!-- 2. CHOICE (Выбор ответа) -->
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

                  <!-- 3. BUILDER (Сборка предложения с дистракторами) -->
                  <SentenceBuilder
                    v-else-if="isBuilder"
                    :options="arrayOptions"
                    :model-value="builderWords"
                    :disabled="Boolean(checkResult?.is_correct) || isChecking"
                    :status="builderStatus"
                    :reset-key="questionKey"
                    @update:model-value="handleBuilderUpdate"
                  />

                  <!-- 4. TRANSLATION (Перевод целого предложения RU->EN / EN->RU, + spelling fallback) -->
                  <div v-else-if="isTranslation" class="space-y-4">
                    <div class="rounded-2xl border border-amber-700/50 bg-[linear-gradient(180deg,rgba(30,18,9,.92),rgba(13,8,4,.96))] px-5 py-4 shadow-inner sm:px-6 sm:py-5">
                      <div class="flex items-start justify-between gap-3">
                        <div class="min-w-0">
                          <p class="text-[10px] font-black uppercase tracking-[0.2em] text-amber-400/70 sm:text-xs">
                            {{ translationDirection }} · Нечёткая проверка опечаток (≥85%)
                          </p>
                          <p v-if="question.russian_word" class="mt-1.5 break-words font-['Cinzel',serif] text-lg font-black text-amber-100 sm:text-xl xl:text-2xl">
                            «{{ question.russian_word }}»
                          </p>
                          <p v-else-if="optionsObject.hint" class="mt-1.5 text-sm text-amber-200/75">
                            💡 {{ optionsObject.hint }}
                          </p>
                        </div>
                      </div>
                    </div>

                    <textarea
                      ref="answerInput"
                      v-model="selectedAnswer"
                      rows="3"
                      inputmode="text"
                      autocomplete="off"
                      autocorrect="off"
                      autocapitalize="off"
                      spellcheck="false"
                      class="spell-input w-full resize-none rounded-2xl border-2 border-amber-800/70 bg-black/45 px-5 py-4 text-base font-bold text-amber-50 outline-none transition placeholder:text-amber-200/30 focus:border-amber-400 focus:shadow-[0_0_22px_-6px_rgba(245,158,11,.45)] disabled:opacity-70 sm:text-lg"
                      placeholder="Введите полный перевод предложения..."
                      :disabled="Boolean(checkResult?.is_correct) || isChecking"
                      @input="handleInput"
                      @keydown.enter.exact.prevent="handleEnter"
                    ></textarea>

                    <!-- Подсветка опечаток при «Почти верно» / «Неверно» -->
                    <div
                      v-if="checkResult?.typo_details?.length"
                      class="rounded-xl border border-amber-500/35 bg-amber-950/40 px-4 py-2.5 text-xs text-amber-100 sm:text-sm"
                    >
                      <span class="font-bold text-amber-300 mr-2">
                        {{ checkResult.is_almost_correct ? 'Детали сверки:' : 'Ошибки в словах:' }}
                      </span>
                      <span
                        v-for="(t, i) in checkResult.typo_details"
                        :key="i"
                        class="mr-2 inline-block rounded border border-amber-600/35 bg-black/40 px-2 py-0.5 text-xs"
                      >
                        <span v-if="t.actual" class="text-red-300 line-through mr-1">{{ t.actual }}</span>
                        <span v-else class="text-amber-300/80">[пропущено слово]</span>
                        <span v-if="checkResult.is_almost_correct && t.expected" class="text-emerald-300 font-bold">→ {{ t.expected }}</span>
                      </span>
                    </div>
                  </div>

                  <!-- 5. QA / DIALOGUE (Ответ по короткому диалогу или абзацу) -->
                  <div v-else-if="isQa" class="space-y-4">
                    <div class="rounded-2xl border border-amber-700/50 bg-[linear-gradient(180deg,rgba(32,19,10,.94),rgba(14,8,4,.97))] p-4 shadow-inner sm:p-5">
                      <div class="mb-2 flex items-center justify-between gap-2">
                        <span class="font-['Cinzel',serif] text-[10px] font-black uppercase tracking-wider text-amber-400 sm:text-xs">
                          📜 {{ question.npc_name || 'Контекст / Диалог' }}
                        </span>
                        <button
                          type="button"
                          class="rounded-lg border border-amber-700/50 bg-amber-950/55 px-3 py-1.5 text-[11px] font-bold text-amber-300 transition hover:border-amber-400 hover:text-amber-100 active:scale-95"
                          @click="speakPrompt(qaPassageText, 0.95)"
                        >
                          🔊 Озвучить текст
                        </button>
                      </div>
                      <p class="break-words text-sm font-medium leading-relaxed text-amber-100/90 [overflow-wrap:anywhere] sm:text-base">
                        {{ qaPassageText }}
                      </p>
                    </div>

                    <QuizChoice
                      v-if="qaChoices.length > 0"
                      :options="qaChoices"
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
                      class="spell-input w-full rounded-2xl border-2 border-amber-800/70 bg-black/45 px-5 py-4 text-base font-bold text-amber-50 outline-none transition placeholder:text-amber-200/30 focus:border-amber-400 disabled:opacity-70 sm:text-lg"
                      placeholder="Введите ответ на английском..."
                      :disabled="Boolean(checkResult?.is_correct) || isChecking"
                      @input="handleInput"
                      @keyup.enter="handleEnter"
                    />
                  </div>

                  <!-- 6. MATCH (Сопоставление пар) -->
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
              </div>
            </div>
          </section>
        </Transition>
      </div>
    </main>

    <!-- Нижняя панель проверки / перехода + «В словарь» + «Теория» -->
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
      :correct-answer="feedbackState === 'wrong' || feedbackState === 'almost' ? correctAnswer : ''"
      :word-to-save="correctAnswer"
      :translation-to-save="question?.prompt || ''"
      @action="primaryAction"
      @open-grammar="showGrammar = true"
    />

    <!-- Подтверждение выхода -->
    <Transition name="confirm-fade">
      <div
        v-if="showExitConfirm"
        class="fixed inset-0 z-[90] flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
        @click.self="showExitConfirm = false"
      >
        <div class="w-full max-w-sm overflow-hidden rounded-3xl border border-amber-500/45 bg-[linear-gradient(180deg,#24160c,#0d0704)] p-5 text-center shadow-[0_30px_80px_rgba(0,0,0,.95)]">
          <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-2xl border border-amber-500/40 bg-amber-950/60 text-2xl">
            🚪
          </div>
          <h3 class="font-['Cinzel',serif] text-base font-black text-amber-100">Покинуть испытание?</h3>
          <p class="mt-1.5 text-[11px] leading-relaxed text-amber-100/60">
            Прогресс текущей сессии не будет завершён. Вы всегда можете вернуться позже.
          </p>
          <div class="mt-5 flex gap-2.5">
            <button
              type="button"
              class="flex-1 rounded-xl border border-amber-700/50 bg-amber-950/45 px-3 py-2.5 text-[11px] font-bold text-amber-200 transition hover:border-amber-400"
              @click="showExitConfirm = false"
            >
              Продолжить
            </button>
            <button
              type="button"
              class="flex-1 rounded-xl border border-red-400/50 bg-red-950/60 px-3 py-2.5 text-[11px] font-black text-red-200 transition hover:bg-red-900/70"
              @click="confirmExit"
            >
              Выйти
            </button>
          </div>
        </div>
      </div>
    </Transition>

    <!-- Модальное окно грамматической справки (теория урока из БД + справка по типу) -->
    <GrammarModal
      :open="showGrammar"
      :note="grammarNote"
      @close="showGrammar = false"
    />

    <!-- Модальное окно: Жизни исчерпаны (не показываем в режиме предпросмотра) -->
    <OutOfLivesModal
      :open="!preview && lives <= 0"
      @exit="$emit('close')"
      @refilled="handleLivesRefilled"
    />
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue'
import apiClient from '../../api/axios'
import { usePlayerStore } from '../../stores/player'
import { useSound } from '../../composables/useSound'
import { goblinSprite } from '../../composables/useGoblinSprite'
import { goblinPraise, goblinAlmost, goblinGrumble } from '../../data/goblinLore'
import { resolveGrammarNote } from '../../data/grammarNotes'
import ProgressBar from './ProgressBar.vue'
import QuizChoice from './QuizChoice.vue'
import SentenceBuilder from './SentenceBuilder.vue'
import WordMatch from './WordMatch.vue'
import ListeningQuiz from './ListeningQuiz.vue'
import OutOfLivesModal from './OutOfLivesModal.vue'
import GrammarModal from './GrammarModal.vue'
import FeedbackBottomSheet from './FeedbackBottomSheet.vue'
import LessonSummary from './LessonSummary.vue'

const props = defineProps({
  lesson: { type: Object, required: true },
  preview: { type: Boolean, default: false }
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
const listeningAnswer = ref('')
const builderWords = ref([])
const checkResult = ref(null)
const isChecking = ref(false)
const errorsCount = ref(0)
const lives = ref(Number(playerStore.lives ?? 5))
const sessionXp = ref(0)
const combo = ref(0)
const finished = ref(false)
const summary = ref(null)
const showExitConfirm = ref(false)

const answerInput = ref(null)
const listeningRef = ref(null)
const feedbackSheet = ref(null)
const showGrammar = ref(false)
const matchPairs = ref([])
const lastWrongSnapshot = ref('')

let previousOverflow = ''

const question = computed(() => questions.value[currentIndex.value] || null)
const total = computed(() => questions.value.length || 1)
const questionKey = computed(() => question.value?.id ?? `q-${currentIndex.value}`)
const questionType = computed(() => String(question.value?.question_type || 'choice').toLowerCase())

const isChoiceType = computed(() => questionType.value === 'choice')
const isBuilder = computed(() => questionType.value === 'builder')
const isMatch = computed(() => questionType.value === 'match')
const isTranslation = computed(() => ['translation', 'spelling', 'writing'].includes(questionType.value))
const isQa = computed(() => ['qa', 'dialogue'].includes(questionType.value))

const optionsObject = computed(() => {
  const raw = question.value?.options
  return raw && typeof raw === 'object' && !Array.isArray(raw) ? raw : {}
})

const arrayOptions = computed(() => {
  const raw = question.value?.options
  if (Array.isArray(raw)) return raw.map(String)
  if (Array.isArray(optionsObject.value.choices)) return optionsObject.value.choices.map(String)
  return []
})

const qaPassageText = computed(() => {
  return optionsObject.value.passage || question.value?.npc_speech || question.value?.prompt || ''
})

const qaChoices = computed(() => {
  if (!isQa.value) return []
  return arrayOptions.value
})

const translationDirection = computed(() => {
  return optionsObject.value.direction || 'RU → EN'
})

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

const matchReference = computed(() => {
  if (correctAnswer.value) return correctAnswer.value
  if (!isMatch.value) return ''
  return matchEntries.value.map((entry) => `${entry.key}:${entry.value}`).join(', ')
})

const builderStatus = computed(() => choiceStatus.value)

function makeAnswerSnapshot() {
  if (questionType.value === 'listening') {
    return String(listeningRef.value?.getUserAnswer?.() ?? listeningAnswer.value ?? '').trim()
  }
  if (isBuilder.value) return builderWords.value.join(' ').trim()
  if (isMatch.value) {
    return [...matchPairs.value]
      .map((pair) => `${pair.key}:${pair.value}`)
      .sort()
      .join('|')
  }
  return String(selectedAnswer.value || '').trim()
}

const hasWrongUnchanged = computed(() => {
  if (!lastWrongSnapshot.value) return false
  if (checkResult.value?.is_correct) return false
  return makeAnswerSnapshot() === lastWrongSnapshot.value
})

const canCheck = computed(() => {
  if (!question.value || isChecking.value || finished.value) return false
  if (checkResult.value?.is_correct) return false
  if (hasWrongUnchanged.value) return false
  if (questionType.value === 'listening') {
    return Boolean(listeningRef.value?.getUserAnswer?.()?.trim() || listeningAnswer.value.trim())
  }
  if (isBuilder.value) return builderWords.value.length > 0
  if (isMatch.value) return matchEntries.value.length > 0 && matchPairs.value.length === matchEntries.value.length
  return selectedAnswer.value.trim().length > 0
})

const currentAnswer = computed(() => {
  if (isBuilder.value) return builderWords.value.join(' ')
  if (isMatch.value) return matchPairs.value.map((pair) => `${pair.key}:${pair.value}`).join(', ')
  return selectedAnswer.value
})

const typeMeta = computed(() => {
  const map = {
    choice: { icon: '🎯', label: 'Выбор ответа' },
    listening: { icon: '🎧', label: 'Аудирование' },
    builder: { icon: '🧩', label: 'Сборка с дистракторами' },
    match: { icon: '🔗', label: 'Сопоставление пар' },
    translation: { icon: '✍️', label: 'Перевод предложения' },
    spelling: { icon: '✍️', label: 'Письменный перевод' },
    qa: { icon: '💬', label: 'Понимание текста / Диалог' },
    dialogue: { icon: '💬', label: 'Диалог в таверне' }
  }
  return map[questionType.value] || { icon: '📜', label: 'Задание' }
})

// ── Интерактивный Гоблин внутри рамки ───────────────────────────────────
const goblinMood = computed(() => {
  if (!checkResult.value) return lastWrongSnapshot.value ? 'angry' : 'idle'
  if (checkResult.value.is_almost_correct) return 'almost'
  if (checkResult.value.is_correct) return 'happy'
  return 'angry'
})

const goblinPortraitSrc = computed(() => {
  const spriteMood = goblinMood.value === 'almost' ? 'happy' : goblinMood.value
  return goblinSprite(spriteMood)
})

const frameGlowClass = computed(() => {
  if (!checkResult.value) return 'border-amber-600/55'
  if (checkResult.value.is_almost_correct) {
    return 'border-amber-400 shadow-[0_0_45px_-8px_rgba(251,191,36,0.45)]'
  }
  if (checkResult.value.is_correct) {
    return 'border-emerald-400/80 shadow-[0_0_45px_-6px_rgba(16,185,129,0.45)]'
  }
  return 'border-red-500/80 shadow-[0_0_40px_-8px_rgba(239,68,68,0.45)] animate-frame-shake'
})

const goblinSpeech = computed(() => {
  if (isChecking.value) return 'Хм, сверяю твой ответ с древними свитками гильдии...'
  if (!checkResult.value) {
    if (lastWrongSnapshot.value) {
      return 'Исправь ошибку и снова нажми «Проверить ответ», чтобы пойти дальше!'
    }
    if (questionType.value === 'listening') {
      return 'Навостри уши! Нажми «Слушать» — при необходимости замедли речь кнопкой 0.75×.'
    }
    if (isBuilder.value) {
      return 'Осторожнее: среди рун-слов спрятаны лишние слова-ловушки! Не бери ненужные.'
    }
    if (isTranslation.value) {
      return 'Переведи целую фразу. Мелкие опечатки (≥85%) я прощу без потери сердца!'
    }
    if (isQa.value) {
      return 'Прочти короткий отрывок внимательно и выбери точный ответ по смыслу.'
    }
    if (isMatch.value) {
      return 'Соедини все английские слова слева с их точными переводами справа.'
    }
    return 'Выбери единственно верный вариант. Набери серию ответов подряд для комбо XP!'
  }

  const idx = currentIndex.value
  if (checkResult.value.is_almost_correct) {
    return `${goblinAlmost[idx % goblinAlmost.length]} Точная запись: «${checkResult.value.correct_answer}».`
  }
  if (checkResult.value.is_correct) {
    const comboMsg = combo.value >= 2 ? ` Комбо ×${combo.value >= 4 ? '2.0' : '1.5'}!` : ''
    const expl = checkResult.value.explanation ? ` (${checkResult.value.explanation})` : ''
    return `${goblinPraise[idx % goblinPraise.length]}${comboMsg}${expl}`
  }
  const expl = checkResult.value.explanation || 'Исправь ответ и нажми «Проверить ответ», чтобы пройти дальше.'
  return `${goblinGrumble[idx % goblinGrumble.length]} ${expl}`
})

const feedbackState = computed(() => {
  if (isChecking.value) return 'checking'
  if (!checkResult.value) return 'idle'
  if (checkResult.value.is_network_error) return 'network'
  if (checkResult.value.is_almost_correct) return 'almost'
  return checkResult.value.is_correct ? 'correct' : 'wrong'
})

const feedbackTitle = computed(() => {
  if (isChecking.value) return 'Гримток проверяет карту...'
  if (!checkResult.value) {
    return lastWrongSnapshot.value ? 'Ответ изменён — проверьте снова' : 'Готовы к проверке?'
  }
  if (checkResult.value.is_network_error) return 'Связь с сервером прервана'
  if (checkResult.value.is_almost_correct) return 'Почти верно! Мелкая опечатка'
  if (checkResult.value.is_correct) return 'Верно! Заклинание сработало'
  return props.preview ? 'Ошибка (режим предпросмотра)' : 'Неверно! Потеряно 1 ❤️'
})

const feedbackText = computed(() => {
  if (isChecking.value) return 'Сверяем ответ с базой знаний.'
  if (!checkResult.value) {
    return lastWrongSnapshot.value
      ? 'Нажмите «Проверить ответ», чтобы подтвердить правильное решение.'
      : 'Сделайте выбор и нажмите «Проверить ответ».'
  }
  if (!checkResult.value.is_correct) {
    const expl = checkResult.value.explanation ? `${checkResult.value.explanation} ` : ''
    return `${expl}Исправьте ответ и проверьте снова, чтобы перейти к следующему вопросу.`
  }
  return checkResult.value.explanation || checkResult.value.message || ''
})

const primaryLabel = computed(() => {
  if (isChecking.value) return 'Проверяем...'
  if (checkResult.value?.is_correct) {
    return currentIndex.value < total.value - 1 ? 'Далее' : 'Завершить урок'
  }
  if (hasWrongUnchanged.value) return 'Измените ответ'
  return 'Проверить ответ'
})

const primaryIcon = computed(() => {
  if (checkResult.value?.is_correct) {
    return currentIndex.value < total.value - 1 ? '➔' : '🏆'
  }
  if (hasWrongUnchanged.value) return '✎'
  return '⚜'
})

const primaryDisabled = computed(() => {
  if (isChecking.value) return true
  if (checkResult.value?.is_correct) return false
  return !canCheck.value
})

// Объединяем теорию урока из БД со справкой по типу упражнения
const grammarNote = computed(() => {
  const base = resolveGrammarNote(question.value, questionType.value)
  const theoryText = lessonMeta.value?.theory_text || props.lesson?.theory_text
  if (!theoryText) return base

  const paragraphs = String(theoryText)
    .split(/\n+/)
    .map((line) => line.replace(/\*\*/g, '').trim())
    .filter(Boolean)

  return {
    ...base,
    title: lessonMeta.value?.title || base.title,
    level: lessonMeta.value?.level || base.level,
    sections: [
      {
        heading: 'Правило текущего урока',
        body: paragraphs,
        examples: []
      },
      ...(base.sections || [])
    ]
  }
})

function normalizeOptions(raw) {
  if (Array.isArray(raw)) return raw.map(String)
  if (typeof raw === 'string') {
    try {
      const parsed = JSON.parse(raw)
      return parsed
    } catch {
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
    correct_answer: rawQuestion.correct_answer ?? rawQuestion.correctAnswer ?? ''
  }
}

async function loadQuestions() {
  loading.value = true
  loadError.value = ''

  try {
    const { data } = await apiClient.get(`/api/lessons/${props.lesson.id}/study`, {
      params: props.preview ? { preview: true } : undefined,
      timeout: 8000
    })
    lessonMeta.value = data || null
    const serverQuestions = Array.isArray(data?.questions) ? data.questions.filter((item) => item && item.prompt) : []
    questions.value = serverQuestions.map(normalizeQuestion)

    if (!questions.value.length) {
      loadError.value = 'В этом уроке пока нет вопросов. Преподаватель может добавить их в Мастерской.'
    } else {
      currentIndex.value = 0
      resetForQuestion()
    }
  } catch (error) {
    console.error('[QuizScreen] Ошибка загрузки урока:', error)
    loadError.value = error.response?.data?.detail || 'Не удалось загрузить задания урока с сервера.'
  } finally {
    loading.value = false
  }
}

function resetForQuestion() {
  selectedAnswer.value = ''
  listeningAnswer.value = ''
  builderWords.value = []
  checkResult.value = null
  isChecking.value = false
  matchPairs.value = []
  lastWrongSnapshot.value = ''

  nextTick(() => {
    if (isTranslation.value || (isQa.value && qaChoices.value.length === 0)) {
      answerInput.value?.focus?.()
    }
  })
}

function handleChoiceUpdate(value) {
  if (isChecking.value) return
  selectedAnswer.value = value
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
  playSound('select')
}

function handleMatchUpdate(pairs) {
  if (isChecking.value) return
  matchPairs.value = Array.isArray(pairs) ? pairs : []
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
}

function handleBuilderUpdate(words) {
  builderWords.value = Array.isArray(words) ? words : []
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
}

function handleInput() {
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
}

function handleListeningAnswerChange(val) {
  listeningAnswer.value = val
  if (checkResult.value && !checkResult.value.is_correct) checkResult.value = null
}

function handleListeningChecking(val) {
  isChecking.value = Boolean(val)
}

function handleEnter() {
  if (checkResult.value?.is_correct) nextQuestion()
  else if (canCheck.value) submitAnswer()
}

function speakPrompt(text, rate = 1) {
  if (text) speakText(text, rate)
}

function handleListeningResult(res) {
  checkResult.value = res
  isChecking.value = false
  if (res.is_network_error) return

  if (res.is_correct) {
    lastWrongSnapshot.value = ''
    combo.value += 1
    const mult = combo.value >= 4 ? 2.0 : combo.value >= 2 ? 1.5 : 1.0
    const xpGain = Math.round(Number(res.earned_xp || 15) * mult)
    sessionXp.value += xpGain
    if (!props.preview) playerStore.addXp(xpGain)
    playSound('correct')
    nextTick(() => feedbackSheet.value?.focusAction?.())
  } else {
    lastWrongSnapshot.value = makeAnswerSnapshot()
    combo.value = 0
    errorsCount.value += 1
    if (!props.preview) {
      if (typeof res.lives_left === 'number') {
        lives.value = res.lives_left
        playerStore.setLives(res.lives_left)
      } else {
        lives.value = Math.max(0, lives.value - 1)
        playerStore.setLives(lives.value)
      }
    }
    playSound('wrong')
  }
}

function handleLivesRefilled(data) {
  if (data?.lives !== undefined) {
    lives.value = data.lives
    playerStore.setLives(data.lives)
  }
}

function normalizeOfflineText(text) {
  return String(text || '')
    .toLowerCase()
    .replace(/[’‘`]/g, "'")
    .replace(/[^a-zа-яё0-9'\s]/gi, ' ')
    .replace(/\s+/g, ' ')
    .trim()
}

function evaluateAnswerLocally(q, answer) {
  const targetRaw = String(q?.correct_answer || '').trim()
  const userRaw = String(answer || '').trim()
  const type = String(q?.question_type || 'choice').toLowerCase()

  let ok = false
  if (type === 'match') {
    const parseSet = (s) =>
      s
        .split(',')
        .map((item) => item.trim().toLowerCase())
        .filter((item) => item.includes(':'))
        .sort()
        .join('|')
    ok = parseSet(userRaw) === parseSet(targetRaw)
  } else if (type === 'builder' || ['translation', 'spelling', 'writing'].includes(type)) {
    ok = normalizeOfflineText(userRaw) === normalizeOfflineText(targetRaw)
  } else {
    ok = userRaw.toLowerCase() === targetRaw.toLowerCase()
  }

  const nextLives = ok || props.preview ? lives.value : Math.max(0, lives.value - 1)
  return {
    is_correct: ok,
    is_almost_correct: false,
    similarity_percent: ok ? 100 : 0,
    typo_details: [],
    earned_xp: ok ? 15 : 0,
    lives_left: nextLives,
    correct_answer: targetRaw,
    explanation: q?.explanation || '',
    message: ok ? 'Верно! (+15 XP)' : 'Неверно. Исправьте ответ и проверьте снова.'
  }
}

async function submitAnswer() {
  if (!canCheck.value || isChecking.value) return

  if (questionType.value === 'listening' && listeningRef.value?.verifyAudioAnswer) {
    await listeningRef.value.verifyAudioAnswer()
    return
  }

  isChecking.value = true
  const q = question.value
  const answer = currentAnswer.value
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), 5000)

  try {
    let data
    try {
      const response = await apiClient.post(
        `/api/lessons/${props.lesson.id}/check-answer`,
        { question_id: q.id, user_answer: answer, preview: props.preview },
        { timeout: 5000, signal: controller.signal }
      )
      data = response.data
    } catch (error) {
      console.warn('[QuizScreen] check-answer fallback to local:', error?.message || error)
      data = evaluateAnswerLocally(q, answer)
    }

    checkResult.value = data

    if (typeof data?.lives_left === 'number' && !props.preview) {
      lives.value = data.lives_left
      playerStore.setLives(data.lives_left)
    }

    if (data?.is_correct) {
      lastWrongSnapshot.value = ''
      combo.value += 1
      const mult = combo.value >= 4 ? 2.0 : combo.value >= 2 ? 1.5 : 1.0
      const xpGain = Math.round(Number(data.earned_xp ?? 15) * mult)
      sessionXp.value += xpGain
      if (!props.preview) playerStore.addXp(xpGain)
      playSound('correct')
      nextTick(() => feedbackSheet.value?.focusAction?.())
    } else {
      lastWrongSnapshot.value = makeAnswerSnapshot()
      combo.value = 0
      errorsCount.value += 1
      playSound('wrong')
    }
  } finally {
    clearTimeout(timer)
    isChecking.value = false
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
  const baseXp = lessonMeta.value?.xp_reward || props.lesson?.xp_reward || 100
  const penaltyXp = Math.min(baseXp, errorsCount.value * 10)
  const localEarnedXp = Math.max(20, baseXp - penaltyXp)

  let serverSummary = null
  try {
    const { data } = await apiClient.post(
      `/api/lessons/${props.lesson.id}/complete`,
      { errors_count: errorsCount.value, preview: props.preview },
      { timeout: 8000 }
    )
    serverSummary = data
    if (!props.preview) {
      if (typeof data?.total_xp === 'number') playerStore.setXp(data.total_xp)
      if (typeof data?.streak_days === 'number') playerStore.setStreak(data.streak_days)
      playerStore.setLives(lives.value)
    }
  } catch (error) {
    console.warn('[QuizScreen] complete endpoint warning:', error?.message || error)
  }

  summary.value = {
    baseXp,
    penaltyXp,
    earnedXp: Number(serverSummary?.earned_xp ?? localEarnedXp),
    totalXp: Number(serverSummary?.total_xp ?? playerStore.xp ?? localEarnedXp),
    streakDays: Number(serverSummary?.streak_days ?? playerStore.streakDays ?? 0),
    lives: lives.value,
    maxLives: 5,
    errorsCount: errorsCount.value,
    totalQuestions: questions.value.length,
    newAchievements: Array.isArray(serverSummary?.new_achievements) ? serverSummary.new_achievements : [],
    isRepeated: Boolean(serverSummary?.is_repeated),
    message: serverSummary?.message || ''
  }

  playSound('fanfare')
  emit('completed', summary.value)
}

function requestExit() {
  if (finished.value || props.preview) {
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
  if (checkResult.value?.is_correct) {
    nextQuestion()
    return
  }
  if (canCheck.value) {
    submitAnswer()
  }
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
    else if (canCheck.value) submitAnswer()
    return
  }

  if ((isChoiceType.value || (isQa.value && qaChoices.value.length > 0)) && /^[1-9]$/.test(event.key)) {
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
  background-color: #1c0f06;
  background-image:
    linear-gradient(180deg, rgba(24, 12, 5, 0.62) 0%, rgba(20, 10, 4, 0.72) 48%, rgba(12, 6, 2, 0.86) 100%),
    radial-gradient(ellipse at 50% 0%, rgba(255, 196, 70, 0.18) 0%, transparent 55%),
    url('/assets/locations/tavern_indoor.jpg');
  background-position: center;
  background-size: cover;
  background-attachment: fixed;
  isolation: isolate;
}

.duolingo-tavern-frame::before {
  content: '';
  position: absolute;
  inset: 5px;
  border-radius: 22px;
  border: 1px solid rgba(245, 158, 11, 0.16);
  pointer-events: none;
}

.frame-rivet {
  position: absolute;
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: radial-gradient(circle at 35% 35%, #fef08a, #b45309 70%);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.9);
  pointer-events: none;
  z-index: 2;
}

.goblin-anim-idle img {
  animation: goblinIdle 3.8s ease-in-out infinite;
}
.goblin-anim-happy img {
  animation: goblinHappy 0.7s ease-in-out 2;
}
.goblin-anim-almost img {
  animation: goblinWink 0.8s ease-in-out 1;
}
.goblin-anim-angry img {
  animation: goblinAngry 0.45s ease-in-out 2;
}

@keyframes goblinIdle {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-4px); }
}
@keyframes goblinHappy {
  0%, 100% { transform: scale(1) translateY(0) rotate(0deg); }
  40% { transform: scale(1.06) translateY(-6px) rotate(-2deg); }
  70% { transform: scale(1.04) translateY(-2px) rotate(2deg); }
}
@keyframes goblinWink {
  0%, 100% { transform: scale(1) rotate(0deg); }
  50% { transform: scale(1.04) rotate(3deg); }
}
@keyframes goblinAngry {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-4px); }
  75% { transform: translateX(4px); }
}

.animate-frame-shake {
  animation: frameShake 0.42s cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
}
@keyframes frameShake {
  10%, 90% { transform: translateX(-2px); }
  20%, 80% { transform: translateX(3px); }
  30%, 50%, 70% { transform: translateX(-4px); }
  40%, 60% { transform: translateX(4px); }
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
</style>
