<template>
  <div class="home-tavern-scene relative min-h-screen w-full overflow-x-hidden pb-16 md:pb-10">
    <!-- Прозрачный верхний оверлей: логотип слева, меню преподавателя и аккаунт справа -->
    <TavernTopBar />

    <!-- Атмосферные слои поверх фоновой сцены -->
    <div class="scene-atmosphere pointer-events-none" aria-hidden="true">
      <span class="torch torch-left"></span>
      <span class="torch torch-right"></span>
      <span class="candle-haze"></span>
      <span class="scene-depth"></span>
    </div>

    <div class="relative z-10 mx-auto w-full max-w-6xl px-3 sm:px-6">
      <!-- ═══════════════════════════════════════════════════════════
           ШАГ 5.5: ГЛОБАЛЬНОЕ ОБЪЯВЛЕНИЕ ПРЕПОДАВАТЕЛЯ (БАННЕР ДНЯ)
           ═══════════════════════════════════════════════════════════ -->
      <div class="pt-[72px] sm:pt-[86px]">
        <Transition name="greeting-fade">
          <div
            v-if="visibleAnnouncement"
            class="announcement-banner relative mb-4 flex items-start gap-3 overflow-hidden rounded-2xl border border-amber-400/50 bg-[linear-gradient(90deg,rgba(69,26,3,0.92)_0%,rgba(40,18,6,0.95)_60%,rgba(24,11,4,0.95)_100%)] px-4 py-3 text-amber-50 shadow-[0_12px_30px_-10px_rgba(245,158,11,0.35),inset_0_1px_0_rgba(255,255,255,0.12)] backdrop-blur-md sm:items-center sm:px-5"
            role="status"
          >
            <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-amber-300/45 bg-amber-500/20 text-lg">
              📢
            </span>
            <div class="min-w-0 flex-1 pr-6">
              <p class="font-['Cinzel',serif] text-[10px] font-black uppercase tracking-[0.18em] text-amber-300">
                {{ visibleAnnouncement.title || 'Весть от наставника' }}
              </p>
              <p class="mt-0.5 break-words text-xs font-medium leading-relaxed text-amber-100/90 sm:text-[13px]">
                {{ visibleAnnouncement.message }}
              </p>
            </div>
            <button
              type="button"
              class="absolute right-2.5 top-2.5 flex h-7 w-7 items-center justify-center rounded-full border border-amber-400/35 bg-black/40 text-xs font-bold text-amber-200/80 transition hover:border-amber-300 hover:bg-amber-900/50 hover:text-amber-50 active:scale-90"
              aria-label="Закрыть объявление"
              @click="dismissAnnouncement"
            >
              ×
            </button>
          </div>
        </Transition>
      </div>

      <!-- ═══════════════════════════════════════════════════════════
           СЦЕНА: закрываемое приветствие и трактирщик за стойкой
           ═══════════════════════════════════════════════════════════ -->
      <section class="tavern-stage relative flex flex-col justify-end">
        <div
          class="hero-grid relative z-10 grid items-end gap-1 md:gap-2"
          :class="isGreetingDismissed ? 'md:grid-cols-[1fr_auto]' : 'md:grid-cols-[1.05fr_0.95fr]'"
        >
          <!-- Приветственный блок с кнопкой закрытия (Шаг 1) -->
          <Transition name="greeting-fade" mode="out-in">
            <div
              v-if="!isGreetingDismissed"
              key="greeting-open"
              class="hero-copy relative min-w-0 rounded-2xl border border-amber-500/25 bg-black/25 px-3 pt-3 pb-4 backdrop-blur-[2px] sm:px-5 sm:pt-4 sm:pb-8 md:pb-12"
            >
              <!-- Кнопка закрытия в правом верхнем углу в стиле фэнтези -->
              <button
                type="button"
                class="greeting-close-btn absolute right-2.5 top-2.5 z-20 flex h-8 w-8 items-center justify-center rounded-full border border-amber-500/45 bg-[radial-gradient(circle_at_35%_30%,#522a0f,#1a0c04)] text-base font-bold leading-none text-amber-200 shadow-[0_4px_12px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.2)] transition hover:scale-105 hover:border-amber-300 hover:text-amber-50 active:scale-95"
                aria-label="Закрыть"
                title="Скрыть приветствие"
                @click="dismissGreeting"
              >
                ×
              </button>

              <div class="mb-3 inline-flex items-center gap-2 rounded-full border border-amber-500/35 bg-black/40 px-3 py-1 text-[9px] font-black uppercase tracking-[0.18em] text-amber-300 shadow-[inset_0_1px_0_rgba(255,255,255,.06)] backdrop-blur-sm sm:text-[10px]">
                <span class="text-xs">🏰</span>
                <span>Таверна «Ржавая Руна»</span>
              </div>

              <h1 class="tavern-title break-words pr-8 text-[26px] font-black leading-[1.04] text-amber-100 drop-shadow-[0_4px_14px_rgba(0,0,0,.95)] sm:text-4xl md:text-[44px]">
                Приветствуем,<br class="hidden sm:block" />
                <span class="bg-gradient-to-b from-amber-100 via-amber-300 to-amber-600 bg-clip-text text-transparent">
                  {{ authStore.userDisplayName }}!
                </span>
              </h1>

              <p class="hero-sub mt-2.5 max-w-lg text-[11px] leading-relaxed text-amber-50/65 drop-shadow-[0_2px_6px_rgba(0,0,0,.9)] sm:text-[13px]">
                Ваш языковой путь продолжается. Раскладывайте карты испытаний A1–C2, сражайтесь
                с боссами уровней и удерживайте ударный режим — трактирщик Гримток уже
                тасует колоду.
              </p>

              <!-- Мини-статистика героя -->
              <div class="mt-3.5 flex flex-wrap items-center gap-1.5 sm:mt-4 sm:gap-2">
                <span class="hero-stat">
                  <span class="text-[13px]">❤️</span>
                  <span class="tabular-nums">{{ playerStore.lives }}</span>
                  <span class="hero-stat-label">жизни</span>
                </span>
                <span class="hero-stat">
                  <span class="text-[13px]">⭐</span>
                  <span class="tabular-nums">{{ playerStore.xp }}</span>
                  <span class="hero-stat-label">XP</span>
                </span>
                <span class="hero-stat">
                  <span class="text-[13px]">🔥</span>
                  <span class="tabular-nums">{{ playerStore.streakDays }}</span>
                  <span class="hero-stat-label">дней</span>
                </span>
              </div>

              <!-- Действия -->
              <div class="mt-4 flex flex-col gap-2 sm:mt-5 sm:flex-row sm:items-center">
                <button
                  v-if="roadmapStore.nextActiveLesson"
                  type="button"
                  class="tavern-btn-gold min-h-[46px] w-full px-5 text-[12px] sm:w-auto sm:text-[13px]"
                  @click="handleContinue"
                >
                  <span>⚔️</span>
                  <span class="min-w-0 text-left">
                    <span class="block text-[9px] font-bold uppercase tracking-[0.18em] opacity-70">Продолжить путь</span>
                    <span class="block max-w-[190px] truncate">{{ roadmapStore.nextActiveLesson.title }}</span>
                  </span>
                </button>

                <router-link
                  to="/achievements"
                  class="tavern-btn-ghost min-h-[46px] w-full px-5 text-[12px] backdrop-blur-sm sm:w-auto"
                >
                  <span>🏆</span>
                  <span>Зал наград</span>
                </router-link>
              </div>
            </div>

            <!-- Компактная панель быстрого запуска, когда приветствие скрыто -->
            <div
              v-else
              key="greeting-closed"
              class="hero-compact flex flex-wrap items-center gap-2 pb-6 sm:pb-10"
            >
              <span class="hero-stat">❤️ {{ playerStore.lives }}</span>
              <span class="hero-stat">⭐ {{ playerStore.xp }} XP</span>
              <span class="hero-stat">🔥 {{ playerStore.streakDays }} дн.</span>
              <button
                v-if="roadmapStore.nextActiveLesson"
                type="button"
                class="tavern-btn-gold min-h-[42px] px-4 text-xs"
                @click="handleContinue"
              >
                <span>⚔️</span>
                <span class="max-w-[180px] truncate">{{ roadmapStore.nextActiveLesson.title }}</span>
              </button>
              <button
                type="button"
                class="rounded-full border border-amber-700/45 bg-black/40 px-3 py-1.5 text-[10px] font-bold text-amber-300/70 transition hover:border-amber-400 hover:text-amber-100"
                @click="restoreGreeting"
              >
                Показать приветствие
              </button>
            </div>
          </Transition>

          <!-- Гоблин за стойкой -->
          <div class="goblin-slot relative z-0 flex justify-center md:justify-end md:pr-3">
            <div class="goblin-frame">
              <GoblinBarkeep :mood="goblinMood" />
            </div>
          </div>
        </div>

        <!-- ═══════════════════════════════════════════════════════════
             СТОЙКА: гримуар, карты уровней A1–C2 и сердце
             ═══════════════════════════════════════════════════════════ -->
        <div class="tavern-counter relative z-20">
          <span class="counter-edge" aria-hidden="true"></span>

          <div class="props-row mx-auto grid w-full grid-cols-[48px_minmax(0,1fr)_48px] items-end gap-1.5 px-1 pb-2 pt-3 sm:grid-cols-[100px_minmax(0,1fr)_100px] sm:gap-3 sm:px-3 md:grid-cols-[112px_minmax(0,1fr)_112px]">
            <GrimoireProp @open="openGrimoire" />

            <div class="min-w-0 pb-0.5">
              <LevelDeck
                :levels="roadmapStore.levels"
                :active-level="roadmapStore.activeLevel"
                @select-level="handleLevelChange"
              />
            </div>

            <HeartRelic @open="openHeartGame" />
          </div>
        </div>
      </section>

      <!-- ═══════════════════════════════════════════════════════════
           ШАГ 6.3: НЕНАВЯЗЧИВЫЕ ONBOARDING TOOLTIPS ДЛЯ НОВИЧКОВ
           ═══════════════════════════════════════════════════════════ -->
      <Transition name="greeting-fade">
        <div
          v-if="!isOnboardingDone"
          class="mt-4 flex flex-col gap-3 rounded-2xl border border-amber-500/35 bg-[linear-gradient(180deg,rgba(36,21,11,0.92),rgba(14,8,4,0.96))] px-4 py-3.5 shadow-xl sm:flex-row sm:items-center sm:justify-between"
        >
          <div class="flex items-start gap-3">
            <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-amber-400/40 bg-amber-950/70 text-lg">
              🧭
            </span>
            <div class="min-w-0">
              <p class="font-['Cinzel',serif] text-[10px] font-black uppercase tracking-[0.18em] text-amber-300">
                Путеводитель новичка ({{ onboardingStep + 1 }}/{{ onboardingTips.length }})
              </p>
              <p class="mt-0.5 text-xs font-medium text-amber-100/85">
                {{ onboardingTips[onboardingStep] }}
              </p>
            </div>
          </div>
          <div class="flex shrink-0 items-center gap-2 self-end sm:self-center">
            <button
              v-if="onboardingStep < onboardingTips.length - 1"
              type="button"
              class="rounded-xl border border-amber-400/50 bg-amber-500/20 px-3 py-1.5 text-[11px] font-bold text-amber-200 transition hover:bg-amber-500/30"
              @click="onboardingStep++"
            >
              Далее ➔
            </button>
            <button
              type="button"
              class="rounded-xl border border-emerald-400/50 bg-emerald-600/25 px-3 py-1.5 text-[11px] font-bold text-emerald-200 transition hover:bg-emerald-600/40"
              @click="finishOnboarding"
            >
              Понятно ✓
            </button>
          </div>
        </div>
      </Transition>

      <!-- ═══════════════════════════════════════════════════════════
           КАРТЫ ИСПЫТАНИЙ: уроки выбранного уровня
           ═══════════════════════════════════════════════════════════ -->
      <section class="lessons-section relative z-10 mt-5 sm:mt-7">
        <header class="lessons-plaque">
          <span class="plaque-line"></span>
          <span class="flex items-center gap-2 whitespace-nowrap">
            <span class="text-[11px] text-amber-400 sm:text-sm">⚜</span>
            <span>Карты испытаний · {{ roadmapStore.activeLevel }}</span>
            <span class="text-[11px] text-amber-400 sm:text-sm">⚜</span>
          </span>
          <span class="plaque-line"></span>
        </header>

        <div class="lessons-board">
          <div
            v-if="roadmapStore.error && !roadmapStore.roadmapTree.length"
            class="flex flex-col items-center justify-center gap-3 py-10 text-center"
          >
            <span class="text-3xl">📡</span>
            <p class="text-xs text-amber-200/75">{{ roadmapStore.error }}</p>
            <button
              type="button"
              class="tavern-btn-gold px-4 py-2 text-xs"
              @click="roadmapStore.fetchRoadmap(roadmapStore.activeLevel)"
            >
              ↻ Повторить загрузку с сервера
            </button>
          </div>

          <Transition v-else name="deck-swap" mode="out-in">
            <RoadmapPath
              :key="roadmapStore.activeLevel"
              :nodes="roadmapStore.roadmapTree"
              :level-meta="roadmapStore.currentLevelMeta"
              :completed-count="roadmapStore.completedCount"
              :total-count="roadmapStore.totalCount"
              :progress-percent="roadmapStore.progressPercent"
              :earned-xp="roadmapStore.earnedXp"
              :loading="roadmapStore.isLoading"
              @start-lesson="handleStartLesson"
            />
          </Transition>
        </div>
      </section>

      <!-- ═══════════════════════════════════════════════════════════
           СВИТОК СОВЕТОВ ТРАКТИРЩИКА
           ═══════════════════════════════════════════════════════════ -->
      <button
        type="button"
        class="goblin-tip-scroll group mt-4 sm:mt-5"
        title="Нажмите, чтобы получить следующий совет"
        @click="cycleTip"
      >
        <span class="tip-seal">📜</span>
        <span class="min-w-0 flex-1 text-left">
          <span class="block text-[9px] font-black uppercase tracking-[0.2em] text-amber-500/80">
            Совет трактирщика Гримтока
          </span>
          <span class="mt-1 block break-words text-[12px] font-semibold italic leading-relaxed text-amber-100/85 [overflow-wrap:anywhere] sm:text-sm">
            «{{ currentTip }}»
          </span>
        </span>
        <span class="tip-next shrink-0">
          Дальше
          <span class="transition-transform group-hover:translate-x-0.5">➔</span>
        </span>
      </button>
    </div>

    <!-- Уведомление мини-игры -->
    <Transition name="toast-rise">
      <div
        v-if="tttNotice"
        class="fixed bottom-20 left-1/2 z-[400] w-[min(92vw,420px)] -translate-x-1/2 rounded-xl border border-amber-500/45 bg-[linear-gradient(180deg,rgba(42,25,13,.98),rgba(14,8,4,.99))] px-4 py-2.5 text-center text-[11px] font-semibold text-amber-100 shadow-[0_20px_50px_rgba(0,0,0,.85)] sm:bottom-8"
        role="status"
      >
        {{ tttNotice }}
      </div>
    </Transition>

    <Teleport to="body">
      <!-- Полноэкранное игровое испытание (обычный урок) -->
      <QuizScreen
        v-if="activeQuizLesson"
        :lesson="activeQuizLesson"
        @close="handleQuizClose"
        @completed="handleQuizCompleted"
      />

      <!-- Интерактивный комикс по итогам уровня -->
      <ComicViewer
        v-if="activeComicLesson"
        :title="activeComicLesson.content_data?.title || activeComicLesson.title"
        :frames="activeComicLesson.content_data?.frames || []"
        @close="handleComicClose"
      />

      <!-- Босс-файт уровня (QTE) -->
      <BossFight
        v-if="activeBossLesson"
        :boss-id="activeBossLesson.id"
        :level="activeBossLesson.level"
        :boss-name="activeBossLesson.content_data?.boss_name || activeBossLesson.title"
        :boss-title="activeBossLesson.content_data?.boss_title || 'Хранитель уровня'"
        :boss-emoji="activeBossLesson.content_data?.boss_emoji || '👹'"
        :initial-rounds="activeBossLesson.content_data?.rounds || []"
        :player-lives="playerStore.lives"
        :player-xp="playerStore.xp"
        @update-lives="(l) => playerStore.setLives(l)"
        @open-tictactoe="() => { activeBossLesson = null; openHeartGame() }"
        @refill-xp="handleBossRefillXp"
        @close="handleBossClose"
      />

      <!-- Мини-игра «Испытание сердца» -->
      <TicTacToeModal
        v-if="showTicTacToe"
        :board="board"
        :game-status="tttStatus"
        :xp="tttXp"
        :lives="tttLives"
        @close="closeHeartGame"
        @player-move="playerMove"
        @reset="resetGame"
        @purchase-life="purchaseLife"
      />
    </Teleport>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import apiClient from '../api/axios'
import { useAuthStore } from '../stores/auth'
import { usePlayerStore } from '../stores/player'
import { useRoadmapStore } from '../stores/roadmap'
import { useSound } from '../composables/useSound'
import { useTicTacToe } from '../composables/useTicTacToe'
import { goblinQuotes } from '../data/goblinLore'
import TavernTopBar from '../components/tavern/TavernTopBar.vue'
import GoblinBarkeep from '../components/tavern/GoblinBarkeep.vue'
import GrimoireProp from '../components/tavern/GrimoireProp.vue'
import LevelDeck from '../components/tavern/LevelDeck.vue'
import HeartRelic from '../components/tavern/HeartRelic.vue'
import RoadmapPath from '../components/roadmap/RoadmapPath.vue'
import QuizScreen from '../components/quiz/QuizScreen.vue'
import ComicViewer from '../components/ComicViewer.vue'
import BossFight from '../components/BossFight.vue'
import TicTacToeModal from '../components/TicTacToeModal.vue'

const router = useRouter()
const authStore = useAuthStore()
const playerStore = usePlayerStore()
const roadmapStore = useRoadmapStore()
const { playSound } = useSound()

const activeQuizLesson = ref(null)
const activeComicLesson = ref(null)
const activeBossLesson = ref(null)
const tipIndex = ref(0)
const showTicTacToe = ref(false)
const tttNotice = ref('')

// ── ШАГ 1: Закрываемое приветствие с сохранением в localStorage по user.id / email ──
const userStorageKey = computed(() => {
  const u = authStore.user
  return String(u?.id || u?.email || 'guest')
})

const greetingStorageKey = computed(() => `engtruck_greeting_dismissed_${userStorageKey.value}`)
const isGreetingDismissed = ref(false)

function syncGreetingState() {
  isGreetingDismissed.value = localStorage.getItem(greetingStorageKey.value) === '1'
}

function dismissGreeting() {
  isGreetingDismissed.value = true
  localStorage.setItem(greetingStorageKey.value, '1')
  playSound('click')
}

function restoreGreeting() {
  isGreetingDismissed.value = false
  localStorage.removeItem(greetingStorageKey.value)
}

// ── ШАГ 1 / 5.5: Глобальное объявление преподавателя ───────────────────
const activeAnnouncement = ref(null)
const isAnnouncementDismissed = ref(false)

const announcementStorageKey = computed(() => {
  if (!activeAnnouncement.value) return ''
  const sig = `${activeAnnouncement.value.id}_${activeAnnouncement.value.updated_at || ''}`
  return `engtruck_ann_dismissed_${userStorageKey.value}_${sig}`
})

const visibleAnnouncement = computed(() => {
  if (!activeAnnouncement.value || !activeAnnouncement.value.is_active) return null
  if (isAnnouncementDismissed.value) return null
  return activeAnnouncement.value
})

async function fetchAnnouncement() {
  try {
    const { data } = await apiClient.get('/api/announcements/active')
    if (data && data.message) {
      activeAnnouncement.value = data
      isAnnouncementDismissed.value = localStorage.getItem(announcementStorageKey.value) === '1'
    } else {
      activeAnnouncement.value = null
    }
  } catch {
    activeAnnouncement.value = null
  }
}

function dismissAnnouncement() {
  isAnnouncementDismissed.value = true
  if (announcementStorageKey.value) {
    localStorage.setItem(announcementStorageKey.value, '1')
  }
  playSound('click')
}

// ── ШАГ 6.3: Onboarding Tooltips для новых пользователей ───────────────
const onboardingStorageKey = computed(() => `engtruck_onboarding_done_${userStorageKey.value}`)
const isOnboardingDone = ref(true)
const onboardingStep = ref(0)
const onboardingTips = [
  'На деревянной стойке выберите любую колоду CEFR от A1 (новичок) до C2 (мастерство).',
  'Кликните по Гримуару слева, чтобы открыть свой словарь, или по Статуэтке Сердца справа — чтобы вернуть жизни в «Крестики-нолики».',
  'На каждом уроке гоблин Гримток помогает подсказками, а за серию верных ответов растёт множитель комбо XP!'
]

function syncOnboardingState() {
  isOnboardingDone.value = localStorage.getItem(onboardingStorageKey.value) === '1'
}

function finishOnboarding() {
  isOnboardingDone.value = true
  localStorage.setItem(onboardingStorageKey.value, '1')
  playSound('click')
}

watch(userStorageKey, () => {
  syncGreetingState()
  syncOnboardingState()
  if (activeAnnouncement.value) {
    isAnnouncementDismissed.value = localStorage.getItem(announcementStorageKey.value) === '1'
  }
}, { immediate: true })

// ── Мини-игра ──────────────────────────────────────────────────────────
const {
  board,
  status: tttStatus,
  notice: tttNoticeSource,
  xp: tttXp,
  lives: tttLives,
  playerMove,
  reset: resetBoard,
  purchaseLife
} = useTicTacToe()

const tips = Array.isArray(goblinQuotes) && goblinQuotes.length
  ? goblinQuotes
  : ['Терпение и эль — вот два верных друга изучающего английский.']

const currentTip = computed(() => tips[tipIndex.value % tips.length])

const goblinMood = computed(() => {
  if (!showTicTacToe.value) return 'idle'
  if (tttStatus.value === 'player_win') return 'happy'
  if (tttStatus.value === 'bot_win') return 'angry'
  return 'idle'
})

let noticeTimer = null

watch(tttNoticeSource, (value) => {
  tttNotice.value = value || ''
  clearTimeout(noticeTimer)
  if (value) {
    noticeTimer = setTimeout(() => { tttNotice.value = '' }, 4200)
  }
})

function cycleTip() {
  tipIndex.value = (tipIndex.value + 1) % tips.length
  playSound('click')
}

function openGrimoire() {
  playSound('select')
  router.push('/dictionary')
}

function openHeartGame() {
  playSound('select')
  showTicTacToe.value = true
}

function closeHeartGame() {
  showTicTacToe.value = false
  resetBoard()
}

function resetGame() {
  resetBoard()
}

async function handleLevelChange(levelId) {
  if (levelId === roadmapStore.activeLevel) return
  playSound('select')
  await roadmapStore.setLevel(levelId)
}

function handleContinue() {
  const lesson = roadmapStore.nextActiveLesson
  if (lesson) handleStartLesson(lesson)
}

function handleStartLesson(lesson) {
  playSound('click')
  if (lesson.node_type === 'comic_node') {
    activeComicLesson.value = lesson
  } else if (lesson.node_type === 'boss_node') {
    activeBossLesson.value = lesson
  } else {
    activeQuizLesson.value = lesson
  }
}

function handleQuizClose() {
  activeQuizLesson.value = null
}

async function handleQuizCompleted() {
  await Promise.allSettled([
    roadmapStore.fetchRoadmap(roadmapStore.activeLevel),
    playerStore.fetchProfile()
  ])
}

async function handleComicClose() {
  const comic = activeComicLesson.value
  activeComicLesson.value = null
  if (comic?.id) {
    try {
      await apiClient.post(`/api/lessons/${comic.id}/complete`, { errors_count: 0 })
      await Promise.allSettled([
        roadmapStore.fetchRoadmap(roadmapStore.activeLevel),
        playerStore.fetchProfile()
      ])
    } catch (e) {
      console.warn('[HomeView] Comic complete error:', e)
    }
  }
}

async function handleBossRefillXp() {
  try {
    await playerStore.purchaseLife()
  } catch (e) {
    console.warn('[HomeView] Boss refill XP failed:', e)
  }
}

async function handleBossClose(outcome) {
  activeBossLesson.value = null
  if (outcome === 'win') {
    await Promise.allSettled([
      roadmapStore.fetchRoadmap(roadmapStore.activeLevel),
      playerStore.fetchProfile()
    ])
  }
}

onMounted(async () => {
  syncGreetingState()
  syncOnboardingState()
  await Promise.allSettled([
    roadmapStore.fetchRoadmap(roadmapStore.activeLevel),
    fetchAnnouncement(),
    playerStore.fetchProfile()
  ])
})
</script>

<style scoped>
/* ═══ Сцена ═══════════════════════════════════════════════════════ */
.tavern-stage {
  --counter-overlap: clamp(26px, 5.4vw, 68px);
  min-height: auto;
}

.hero-copy {
  margin-bottom: calc(var(--counter-overlap) + 10px);
}

.greeting-fade-enter-active,
.greeting-fade-leave-active {
  transition: opacity 0.28s ease, transform 0.28s cubic-bezier(0.16, 1, 0.3, 1);
}

.greeting-fade-enter-from,
.greeting-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.98);
}

.scene-atmosphere {
  position: absolute;
  inset: 0;
  z-index: 1;
  overflow: hidden;
}

.torch {
  position: absolute;
  top: 10%;
  width: 180px;
  height: 300px;
  border-radius: 50%;
  background: radial-gradient(
    ellipse at 50% 40%,
    rgba(251, 191, 36, 0.22) 0%,
    rgba(245, 158, 11, 0.08) 42%,
    transparent 72%
  );
  filter: blur(10px);
  animation: torch-flicker 3.4s ease-in-out infinite;
}

.torch-left {
  left: -70px;
}

.torch-right {
  right: -70px;
  animation-delay: 1.1s;
  animation-duration: 4.1s;
}

.candle-haze {
  position: absolute;
  left: 50%;
  top: 4%;
  width: min(92vw, 900px);
  height: 420px;
  transform: translateX(-50%);
  background: radial-gradient(
    ellipse at 50% 20%,
    rgba(245, 158, 11, 0.1) 0%,
    transparent 66%
  );
  filter: blur(8px);
}

.scene-depth {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(180deg, rgba(3, 2, 1, 0.55) 0%, transparent 24%, transparent 62%, rgba(3, 2, 1, 0.5) 100%),
    radial-gradient(ellipse at 50% 48%, transparent 40%, rgba(0, 0, 0, 0.35) 100%);
}

.tavern-title {
  font-family: 'Cinzel', serif;
  letter-spacing: 0.01em;
}

.hero-sub {
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.85);
}

.hero-stat {
  display: inline-flex;
  align-items: center;
  gap: 0.32rem;
  border-radius: 999px;
  border: 1px solid rgba(180, 83, 9, 0.5);
  background: rgba(10, 6, 3, 0.55);
  padding: 0.26rem 0.6rem;
  font-size: 11px;
  font-weight: 800;
  color: #fcd34d;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(4px);
}

.hero-stat-label {
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: rgba(253, 230, 138, 0.45);
}

.goblin-slot {
  position: relative;
  filter: drop-shadow(0 20px 30px rgba(0, 0, 0, 0.55));
}

.goblin-frame {
  width: clamp(146px, 23vw, 292px);
  aspect-ratio: 3 / 4;
}

.tavern-counter {
  position: relative;
  margin-top: calc(-1 * var(--counter-overlap));
  border-radius: 20px 20px 12px 12px;
  border: 1px solid rgba(120, 53, 15, 0.75);
  background:
    linear-gradient(180deg, rgba(255, 226, 150, 0.16) 0%, rgba(0, 0, 0, 0) 10%),
    repeating-linear-gradient(
      90deg,
      rgba(0, 0, 0, 0.22) 0px,
      rgba(0, 0, 0, 0.22) 1px,
      transparent 1px,
      transparent 78px
    ),
    linear-gradient(180deg, #4a2610 0%, #331a09 22%, #24120a 58%, #140a04 100%);
  box-shadow:
    inset 0 2px 0 rgba(255, 232, 170, 0.26),
    inset 0 -20px 28px rgba(0, 0, 0, 0.55),
    0 26px 46px -22px rgba(0, 0, 0, 0.95);
}

.counter-edge {
  position: absolute;
  left: 0;
  right: 0;
  top: -5px;
  height: 9px;
  border-radius: 999px;
  background: linear-gradient(180deg, #8a4517 0%, #43200a 68%, rgba(20, 10, 4, 0) 100%);
  box-shadow: 0 7px 16px rgba(0, 0, 0, 0.72);
  pointer-events: none;
}

.props-row {
  position: relative;
  z-index: 2;
}

.lessons-plaque {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  padding: 0 0.4rem 0.6rem;
  font-family: 'Cinzel', serif;
  font-size: 9px;
  font-weight: 900;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  color: rgba(253, 230, 138, 0.82);
  text-shadow: 0 1px 0 rgba(0, 0, 0, 0.95), 0 0 18px rgba(245, 158, 11, 0.25);
}

.plaque-line {
  height: 1px;
  flex: 1;
  background: linear-gradient(90deg, transparent, rgba(245, 158, 11, 0.45), transparent);
}

.lessons-board {
  position: relative;
  border-radius: 1.5rem;
  border: 1px solid rgba(120, 53, 15, 0.65);
  background:
    radial-gradient(ellipse at 50% 0%, rgba(245, 158, 11, 0.09) 0%, transparent 55%),
    repeating-linear-gradient(
      90deg,
      rgba(0, 0, 0, 0.16) 0px,
      rgba(0, 0, 0, 0.16) 1px,
      transparent 1px,
      transparent 64px
    ),
    linear-gradient(180deg, rgba(32, 19, 10, 0.94) 0%, rgba(14, 8, 4, 0.97) 100%);
  padding: 0.7rem 0.6rem 0.9rem;
  box-shadow:
    0 30px 60px -28px rgba(0, 0, 0, 0.95),
    inset 0 1px 0 rgba(255, 255, 255, 0.05);
}

.lessons-board::before {
  content: '';
  position: absolute;
  inset: 5px;
  border-radius: 1.25rem;
  border: 1px solid rgba(245, 158, 11, 0.1);
  pointer-events: none;
}

.deck-swap-enter-active,
.deck-swap-leave-active {
  transition: opacity 0.26s ease, transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.deck-swap-enter-from {
  opacity: 0;
  transform: translateY(16px) scale(0.99);
}

.deck-swap-leave-to {
  opacity: 0;
  transform: translateY(-12px) scale(0.99);
}

.goblin-tip-scroll {
  display: flex;
  width: 100%;
  align-items: center;
  gap: 0.75rem;
  border-radius: 1rem;
  border: 1px solid rgba(180, 83, 9, 0.45);
  background:
    linear-gradient(180deg, rgba(245, 230, 190, 0.08) 0%, rgba(0, 0, 0, 0) 40%),
    linear-gradient(180deg, rgba(32, 19, 10, 0.92), rgba(14, 8, 4, 0.95));
  padding: 0.7rem 0.85rem;
  text-align: left;
  box-shadow: 0 16px 34px -20px rgba(0, 0, 0, 0.9), inset 0 1px 0 rgba(255, 255, 255, 0.05);
  transition: border-color 0.2s ease, transform 0.2s ease;
  backdrop-filter: blur(4px);
}

.goblin-tip-scroll:hover {
  border-color: rgba(251, 191, 36, 0.55);
  transform: translateY(-1px);
}

.tip-seal {
  display: flex;
  height: 36px;
  width: 36px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  border-radius: 0.7rem;
  border: 1px solid rgba(245, 158, 11, 0.45);
  background: radial-gradient(circle at 40% 30%, #92400e, #2a1403 80%);
  font-size: 17px;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.15), 0 4px 10px rgba(0, 0, 0, 0.6);
}

.tip-next {
  display: none;
  align-items: center;
  gap: 0.35rem;
  border-radius: 0.6rem;
  border: 1px solid rgba(180, 83, 9, 0.45);
  background: rgba(120, 53, 15, 0.22);
  padding: 0.35rem 0.6rem;
  font-size: 10px;
  font-weight: 800;
  color: rgba(253, 230, 138, 0.8);
}

.toast-rise-enter-active,
.toast-rise-leave-active {
  transition: opacity 0.22s ease, transform 0.24s cubic-bezier(0.16, 1, 0.3, 1);
}

.toast-rise-enter-from,
.toast-rise-leave-to {
  opacity: 0;
  transform: translate(-50%, 12px);
}

@media (min-width: 640px) {
  .lessons-plaque {
    font-size: 10px;
  }
  .lessons-board {
    padding: 1rem 1.1rem 1.2rem;
  }
  .goblin-tip-scroll {
    padding: 0.85rem 1.1rem;
  }
  .tip-next {
    display: inline-flex;
  }
}

@media (max-width: 420px) {
  .hero-stat {
    padding: 0.22rem 0.5rem;
    font-size: 10px;
  }
  .hero-stat-label {
    display: none;
  }
}

@media (prefers-reduced-motion: reduce) {
  .torch {
    animation: none;
  }
  .deck-swap-enter-active,
  .deck-swap-leave-active,
  .toast-rise-enter-active,
  .toast-rise-leave-active,
  .greeting-fade-enter-active,
  .greeting-fade-leave-active {
    transition: none;
  }
}
</style>
