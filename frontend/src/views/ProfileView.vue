<template>
  <div class="profile-view mx-auto min-h-screen w-full max-w-6xl px-4 py-8 pb-24 text-amber-50 sm:px-6">
    <!-- Шапка профиля с аватаром и информацией о студенте -->
    <header class="mb-8 overflow-hidden rounded-3xl border border-amber-500/40 bg-[linear-gradient(180deg,rgba(40,24,13,0.95)_0%,rgba(20,12,6,0.98)_100%)] p-6 sm:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.8),inset_0_1px_0_rgba(255,255,255,0.08)] backdrop-blur-md">
      <div class="flex flex-col sm:flex-row items-center sm:items-start gap-6">
        <div class="relative flex h-24 w-24 shrink-0 items-center justify-center rounded-3xl border-2 border-amber-400 bg-[radial-gradient(circle,#b45309_0%,#1c120c_100%)] text-5xl shadow-[0_0_30px_rgba(245,158,11,0.4)]">
          🧙‍♂️
          <div class="absolute -bottom-2 -right-2 rounded-full border border-amber-300 bg-amber-500 px-2 py-0.5 text-[10px] font-black uppercase text-amber-950 shadow">
            {{ userLevelBadge }}
          </div>
        </div>

        <div class="flex-1 text-center sm:text-left">
          <div class="flex flex-wrap items-center justify-center sm:justify-start gap-3">
            <h1 class="font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-amber-100">
              {{ profile.email || 'student@mkp.by' }}
            </h1>
            <span class="rounded-full border border-amber-500/40 bg-amber-950/60 px-3 py-1 text-xs font-bold uppercase tracking-wider text-amber-300">
              Группа ПО-2409 · МКП
            </span>
          </div>

          <p class="mt-2 text-xs sm:text-sm text-amber-200/70">
            Студент Гильдии Знаний · Учебный год 2026 · Специальность: ПОИТ
          </p>

          <!-- Прогресс текущего ранга -->
          <div class="mt-4 max-w-md">
            <div class="flex justify-between text-[11px] font-bold text-amber-200/80 mb-1">
              <span>Ранг: {{ rankTitle }}</span>
              <span>{{ profile.xp || 0 }} / {{ nextRankXp }} XP</span>
            </div>
            <div class="h-2.5 w-full overflow-hidden rounded-full border border-amber-600/40 bg-black/50">
              <div
                class="h-full rounded-full bg-gradient-to-r from-amber-600 via-amber-400 to-amber-300 transition-all duration-700"
                :style="{ width: `${rankProgressPercent}%` }"
              ></div>
            </div>
          </div>
        </div>
      </div>
    </header>

    <!-- СЕКЦИЯ 1: Крупные карточки аналитики (Сетка 2x2, p-8, min-h-[180px]) -->
    <section class="mb-12">
      <h2 class="mb-6 font-['Cinzel',serif] text-xl font-black uppercase tracking-wider text-amber-200 flex items-center gap-2">
        <span>📊</span>
        <span>Аналитика успеваемости</span>
      </h2>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <!-- 1. Суммарный опыт (XP) -->
        <div class="analytics-card flex min-h-[180px] flex-col justify-between rounded-3xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.96)_100%)] p-8 shadow-[0_15px_40px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.06)] backdrop-blur-md transition-all duration-300 hover:border-amber-400 hover:scale-[1.01]">
          <div class="flex items-start justify-between">
            <div>
              <p class="text-xs font-black uppercase tracking-wider text-amber-400/80">Суммарный опыт</p>
              <h3 class="mt-2 font-['Cinzel',serif] text-3xl sm:text-4xl font-black text-amber-100 tabular-nums">
                {{ profile.xp || 0 }} <span class="text-xl text-amber-400">XP</span>
              </h3>
            </div>
            <div class="flex h-14 w-14 items-center justify-center rounded-2xl border border-amber-400/40 bg-amber-950/60 text-2xl shadow-[0_0_20px_rgba(245,158,11,0.3)]">
              💎
            </div>
          </div>
          <p class="mt-4 text-xs text-amber-200/60 leading-relaxed">
            Накоплено за решение интерактивных тестов, сборку фраз и победы в аудировании.
          </p>
        </div>

        <!-- 2. Серия дней (Daily Streak) -->
        <div class="analytics-card flex min-h-[180px] flex-col justify-between rounded-3xl border border-orange-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.96)_100%)] p-8 shadow-[0_15px_40px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.06)] backdrop-blur-md transition-all duration-300 hover:border-orange-400 hover:scale-[1.01]">
          <div class="flex items-start justify-between">
            <div>
              <p class="text-xs font-black uppercase tracking-wider text-orange-400/80">Непрерывная серия</p>
              <h3 class="mt-2 font-['Cinzel',serif] text-3xl sm:text-4xl font-black text-orange-300 tabular-nums">
                {{ profile.streak_days || 0 }} <span class="text-xl text-orange-400">дней</span>
              </h3>
            </div>
            <div class="flex h-14 w-14 items-center justify-center rounded-2xl border border-orange-400/40 bg-orange-950/60 text-2xl shadow-[0_0_20px_rgba(249,115,22,0.3)]">
              🔥
            </div>
          </div>
          <p class="mt-4 text-xs text-amber-200/60 leading-relaxed">
            Регулярные занятия без пропусков увеличивают бонусный опыт и сохраняют огонь активности.
          </p>
        </div>

        <!-- 3. Пройдено тем (Lessons Solved) -->
        <div class="analytics-card flex min-h-[180px] flex-col justify-between rounded-3xl border border-emerald-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.96)_100%)] p-8 shadow-[0_15px_40px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.06)] backdrop-blur-md transition-all duration-300 hover:border-emerald-400 hover:scale-[1.01]">
          <div class="flex items-start justify-between">
            <div>
              <p class="text-xs font-black uppercase tracking-wider text-emerald-400/80">Пройдено тем курса</p>
              <h3 class="mt-2 font-['Cinzel',serif] text-3xl sm:text-4xl font-black text-emerald-300 tabular-nums">
                {{ completedLessonsCount }} <span class="text-xl text-emerald-400">уроков</span>
              </h3>
            </div>
            <div class="flex h-14 w-14 items-center justify-center rounded-2xl border border-emerald-400/40 bg-emerald-950/60 text-2xl shadow-[0_0_20px_rgba(16,185,129,0.3)]">
              📜
            </div>
          </div>
          <p class="mt-4 text-xs text-amber-200/60 leading-relaxed">
            Успешно пройденные узлы дорожки обучения уровней A1–C2.
          </p>
        </div>

        <!-- 4. Средняя точность (%) -->
        <div class="analytics-card flex min-h-[180px] flex-col justify-between rounded-3xl border border-sky-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.92)_0%,rgba(16,10,5,0.96)_100%)] p-8 shadow-[0_15px_40px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.06)] backdrop-blur-md transition-all duration-300 hover:border-sky-400 hover:scale-[1.01]">
          <div class="flex items-start justify-between">
            <div>
              <p class="text-xs font-black uppercase tracking-wider text-sky-400/80">Средняя точность</p>
              <h3 class="mt-2 font-['Cinzel',serif] text-3xl sm:text-4xl font-black text-sky-300 tabular-nums">
                {{ averageAccuracy }}%
              </h3>
            </div>
            <div class="flex h-14 w-14 items-center justify-center rounded-2xl border border-sky-400/40 bg-sky-950/60 text-2xl shadow-[0_0_20px_rgba(56,189,248,0.3)]">
              🎯
            </div>
          </div>
          <p class="mt-4 text-xs text-amber-200/60 leading-relaxed">
            Высокий процент правильных ответов без потери сердец и штрафов.
          </p>
        </div>
      </div>
    </section>

    <!-- СЕКЦИЯ 2: Интерактивная галерея достижений (Активные / Закрытые с Tooltips) -->
    <section>
      <div class="mb-6 flex flex-wrap items-center justify-between gap-3">
        <h2 class="font-['Cinzel',serif] text-xl font-black uppercase tracking-wider text-amber-200 flex items-center gap-2">
          <span>🎖️</span>
          <span>Книга достижений</span>
        </h2>
        <span class="rounded-full border border-amber-500/30 bg-black/40 px-3 py-1 text-xs font-bold text-amber-300">
          Открыто: {{ unlockedCount }} из {{ achievements.length }}
        </span>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        <div
          v-for="ach in achievements"
          :key="ach.id"
          class="achievement-card group relative flex flex-col justify-between rounded-2xl border p-5 transition-all duration-300"
          :class="[
            ach.is_unlocked
              ? 'border-amber-400/60 bg-[linear-gradient(180deg,rgba(40,24,12,0.92)_0%,rgba(20,12,6,0.96)_100%)] shadow-[0_0_25px_rgba(245,158,11,0.2)] hover:border-amber-300 hover:shadow-[0_0_35px_rgba(245,158,11,0.35)]'
              : 'border-zinc-800 bg-zinc-950/60 opacity-60 grayscale hover:opacity-85'
          ]"
          tabindex="0"
          @click="toggleTooltip(ach.id)"
        >
          <!-- Верх карточки: Иконка и статус -->
          <div class="flex items-start gap-4">
            <div
              class="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl border text-2xl shadow"
              :class="ach.is_unlocked ? 'border-amber-400/60 bg-amber-950/70' : 'border-zinc-700 bg-zinc-900'"
            >
              {{ ach.is_unlocked ? getAchievementIcon(ach.code) : '🔒' }}
            </div>

            <div class="min-w-0 flex-1">
              <h4 class="font-['Cinzel',serif] text-sm font-black text-amber-100 truncate">
                {{ ach.title }}
              </h4>
              <p class="mt-1 text-xs text-amber-200/60 line-clamp-2">
                {{ ach.description }}
              </p>
            </div>
          </div>

          <!-- Низ карточки: статус разблокировки -->
          <div class="mt-4 flex items-center justify-between border-t border-amber-500/20 pt-3 text-[11px]">
            <span v-if="ach.is_unlocked" class="font-bold text-emerald-400 flex items-center gap-1">
              <span>✓</span> Разблокировано
            </span>
            <span v-else class="font-bold text-zinc-500 flex items-center gap-1">
              <span>🔒</span> Заблокировано
            </span>
            <span class="text-[10px] text-amber-300/60">
              {{ ach.is_unlocked ? 'В летописи' : 'Нажмите для условия' }}
            </span>
          </div>

          <!-- Всплывающая подсказка (Tooltip) при hover / tap -->
          <div
            v-if="activeTooltipId === ach.id || false"
            class="tooltip-bubble absolute -top-12 left-1/2 -translate-x-1/2 z-20 w-64 rounded-xl border border-amber-400/80 bg-black/95 px-3 py-2 text-center text-xs font-semibold text-amber-200 shadow-2xl backdrop-blur-md"
          >
            Условие: {{ ach.description }}
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from '../api/axios'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()

const profile = ref({
  email: '',
  xp: 0,
  lives: 5,
  streak_days: 0,
  role: 'student'
})

const achievements = ref([])
const completedLessonsCount = ref(0)
const averageAccuracy = ref(100)
const activeTooltipId = ref(null)

const userLevelBadge = computed(() => {
  const xp = profile.value.xp || 0
  if (xp >= 1000) return 'Ур. 5'
  if (xp >= 500) return 'Ур. 4'
  if (xp >= 250) return 'Ур. 3'
  if (xp >= 100) return 'Ур. 2'
  return 'Ур. 1'
})

const rankTitle = computed(() => {
  const xp = profile.value.xp || 0
  if (xp >= 1000) return 'Магистр грамматики'
  if (xp >= 500) return 'Искатель приключений'
  if (xp >= 250) return 'Оруженосец слов'
  return 'Начинающий путник'
})

const nextRankXp = computed(() => {
  const xp = profile.value.xp || 0
  if (xp < 250) return 250
  if (xp < 500) return 500
  if (xp < 1000) return 1000
  return 2000
})

const rankProgressPercent = computed(() => {
  const xp = profile.value.xp || 0
  return Math.min(100, Math.round((xp / nextRankXp.value) * 100))
})

const unlockedCount = computed(() => {
  return achievements.value.filter(a => a.is_unlocked).length
})

function getAchievementIcon(code) {
  const icons = {
    first_step: '👣',
    streak_master: '🔥',
    perfect_lesson: '⭐',
    boss_slayer_a1: '⚔️',
    boss_slayer_a2: '🛡️',
    boss_slayer_b1: '👑',
    vocab_collector: '📚'
  }
  return icons[code] || '🎖️'
}

function toggleTooltip(id) {
  activeTooltipId.value = activeTooltipId.value === id ? null : id
}

async function loadProfileData() {
  try {
    const [profRes, achRes] = await Promise.all([
      axios.get('/api/user/profile').catch(() => null),
      axios.get('/api/user/achievements').catch(() => null)
    ])

    if (profRes?.data) {
      profile.value = profRes.data
      if (typeof profRes.data.completed_lessons_count === 'number') {
        completedLessonsCount.value = profRes.data.completed_lessons_count
      }
      if (typeof profRes.data.average_accuracy === 'number') {
        averageAccuracy.value = profRes.data.average_accuracy
      }
    } else if (authStore.user) {
      profile.value = {
        email: authStore.user.email,
        xp: authStore.user.xp || 150,
        lives: authStore.user.lives || 5,
        streak_days: authStore.user.streak_days || 3,
        role: authStore.user.role || 'student'
      }
    }

    if (achRes?.data && Array.isArray(achRes.data)) {
      achievements.value = achRes.data
    } else {
      // Стандартный набор достижений при отсутствии данных
      achievements.value = [
        { id: 1, code: 'first_step', title: 'Первый шаг в таверну', description: 'Завершите первый учебный урок на платформе', is_unlocked: true },
        { id: 2, code: 'streak_master', title: 'Хранитель огня', description: 'Удерживайте серию непрерывных занятий 3 дня подряд', is_unlocked: true },
        { id: 3, code: 'perfect_lesson', title: 'Безупречный стрелок', description: 'Пройдите тему без единой ошибки и потери сердец', is_unlocked: true },
        { id: 4, code: 'boss_slayer_a1', title: 'Победитель Гоблина', description: 'Одолейте босса уровня A1 в финальной дуэли', is_unlocked: false },
        { id: 5, code: 'vocab_collector', title: 'Словесный архивариус', description: 'Добавьте 10 новых терминов в персональный словарь', is_unlocked: false },
        { id: 6, code: 'boss_slayer_b1', title: 'Повелитель драконов', description: 'Успешно завершите продвинутый модуль B1', is_unlocked: false }
      ]
    }
  } catch (e) {
    console.error('[ProfileView] Ошибка загрузки:', e)
  }
}

onMounted(() => {
  loadProfileData()
})
</script>

<style scoped>
.profile-view {
  animation: fadeIn 0.4s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
