<template>
  <div class="teacher-studio mx-auto min-h-screen w-full max-w-7xl px-3 py-6 pb-28 text-amber-50 sm:px-6 sm:py-8">
    <!-- RBAC Проверка на уровне компонента -->
    <div
      v-if="!authStore.isTeacher"
      class="mx-auto max-w-lg rounded-3xl border border-red-500/50 bg-red-950/50 p-8 text-center shadow-2xl"
    >
      <div class="mb-3 text-4xl">🛡️</div>
      <h1 class="font-['Cinzel',serif] text-xl font-black text-red-200">Доступ ограничен (HTTP 403)</h1>
      <p class="mt-2 text-xs text-red-100/75">Мастерская наставника доступна только аккаунтам преподавателей и администраторов.</p>
      <router-link to="/" class="mt-5 inline-block rounded-xl border border-amber-400/50 bg-amber-500/20 px-5 py-2.5 text-xs font-bold text-amber-200">
        Вернуться в таверну
      </router-link>
    </div>

    <template v-else>
      <!-- ═══ ШАПКА МАСТЕРСКОЙ НАСТАВНИКА ═══ -->
      <header class="mb-6 overflow-hidden rounded-3xl border border-amber-500/45 bg-[linear-gradient(180deg,rgba(42,25,13,0.96)_0%,rgba(19,11,5,0.98)_100%)] p-5 sm:p-7 shadow-[0_20px_50px_rgba(0,0,0,0.85),inset_0_1px_0_rgba(255,255,255,0.08)]">
        <div class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div class="inline-flex items-center gap-2 rounded-full border border-purple-400/40 bg-purple-950/60 px-3 py-1 text-[10px] font-black uppercase tracking-wider text-purple-200">
              <span>🧙‍♂️</span>
              <span>Студия преподавателя · RBAC ({{ authStore.userRole }})</span>
            </div>
            <h1 class="mt-2 font-['Cinzel',serif] text-2xl sm:text-3xl font-black text-amber-100">
              Управление курсами A1–C2 и аналитика
            </h1>
            <p class="mt-1 text-xs text-amber-200/60">
              Единый источник данных: любые изменения сразу применяются у всех студентов.
            </p>
          </div>

          <!-- Вкладки студии -->
          <nav class="flex flex-wrap gap-2" aria-label="Разделы студии преподавателя">
            <button
              v-for="tab in tabs"
              :key="tab.id"
              type="button"
              class="flex items-center gap-1.5 rounded-xl border px-3.5 py-2 text-xs font-bold transition active:scale-95"
              :class="
                activeTab === tab.id
                  ? 'border-amber-300 bg-gradient-to-r from-amber-500 to-amber-600 text-amber-950 shadow-[0_0_18px_rgba(245,158,11,0.35)]'
                  : 'border-amber-700/45 bg-black/35 text-amber-200/80 hover:border-amber-400/60 hover:text-amber-100'
              "
              @click="switchTab(tab.id)"
            >
              <span>{{ tab.icon }}</span>
              <span>{{ tab.label }}</span>
            </button>
          </nav>
        </div>
      </header>

      <!-- Глобальное статус-уведомление -->
      <Transition name="fade">
        <div
          v-if="statusMessage"
          class="mb-5 flex items-center justify-between gap-3 rounded-2xl border px-4 py-3 text-xs font-bold shadow-lg"
          :class="statusIsError ? 'border-red-500/50 bg-red-950/75 text-red-100' : 'border-emerald-500/50 bg-emerald-950/75 text-emerald-100'"
        >
          <span>{{ statusIsError ? '⚠️' : '✓' }} {{ statusMessage }}</span>
          <button type="button" class="text-sm opacity-75 hover:opacity-100" @click="statusMessage = ''">✕</button>
        </div>
      </Transition>

      <!-- ═════════════════════════════════════════════════════════════
           РАЗДЕЛ 1: НАВИГАТОР ПО КУРСАМ A1–C2 И РЕДАКТОР УРОКОВ
           ═════════════════════════════════════════════════════════════ -->
      <section v-if="activeTab === 'courses'" class="space-y-6">
        <!-- Вкладки уровней A1–C2 -->
        <div class="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-amber-700/40 bg-black/35 p-3">
          <div class="flex flex-wrap gap-2">
            <button
              v-for="lvl in LEVELS"
              :key="lvl"
              type="button"
              class="flex items-center gap-2 rounded-xl border px-3.5 py-2 font-['Cinzel',serif] text-xs font-black transition"
              :class="
                selectedLevel === lvl
                  ? 'border-amber-300 bg-amber-500/25 text-amber-100 shadow-[0_0_14px_rgba(245,158,11,0.3)]'
                  : 'border-amber-800/50 bg-black/40 text-amber-200/60 hover:border-amber-500/60 hover:text-amber-100'
              "
              @click="selectLevel(lvl)"
            >
              <span>{{ lvl }}</span>
              <span class="rounded-full bg-black/50 px-1.5 py-0.5 font-sans text-[10px] text-amber-300">
                {{ levelLessonsCount(lvl) }}
              </span>
            </button>
          </div>

          <button
            type="button"
            class="flex items-center gap-1.5 rounded-xl border border-emerald-400/60 bg-emerald-600/25 px-4 py-2 text-xs font-black text-emerald-200 transition hover:bg-emerald-600/40 active:scale-95"
            @click="startNewLesson"
          >
            <span>+</span>
            <span>Создать урок ({{ selectedLevel }})</span>
          </button>
        </div>

        <div class="grid grid-cols-1 gap-6 lg:grid-cols-[340px_minmax(0,1fr)]">
          <!-- Левая колонка: список уроков уровня -->
          <aside class="space-y-3 rounded-3xl border border-amber-700/40 bg-[linear-gradient(180deg,rgba(32,19,10,0.92),rgba(14,8,4,0.96))] p-4 shadow-xl">
            <div class="flex items-center justify-between px-1">
              <h2 class="font-['Cinzel',serif] text-sm font-black uppercase tracking-wider text-amber-200">
                Уроки курса {{ selectedLevel }}
              </h2>
              <span v-if="isLoadingLessons" class="text-[10px] text-amber-400 animate-pulse">Загрузка...</span>
            </div>

            <div v-if="filteredLevelLessons.length === 0" class="rounded-2xl border border-amber-800/30 bg-black/30 p-6 text-center text-xs text-amber-200/50">
              В уровне {{ selectedLevel }} пока нет уроков. Нажмите «Создать урок».
            </div>

            <div v-else class="space-y-2.5 max-h-[68vh] overflow-y-auto pr-1">
              <div
                v-for="l in filteredLevelLessons"
                :key="l.id"
                class="group rounded-2xl border p-3.5 transition cursor-pointer"
                :class="
                  editingLesson.id === l.id
                    ? 'border-amber-400 bg-amber-950/55 shadow-[0_0_18px_rgba(245,158,11,0.25)]'
                    : 'border-amber-800/45 bg-black/35 hover:border-amber-600/60'
                "
                @click="selectLessonForEdit(l)"
              >
                <div class="flex items-start justify-between gap-2">
                  <div class="min-w-0">
                    <div class="flex flex-wrap items-center gap-1.5 mb-1">
                      <span class="rounded bg-black/50 px-1.5 py-0.5 text-[9px] font-black text-amber-300">
                        #{{ l.order_index }}
                      </span>
                      <span
                        class="rounded-full px-2 py-0.5 text-[9px] font-bold"
                        :class="l.is_published ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40' : 'bg-zinc-800 text-zinc-300 border border-zinc-600/40'"
                      >
                        {{ l.is_published ? 'Опубликован' : 'Черновик' }}
                      </span>
                      <span v-if="l.node_type !== 'lesson'" class="rounded-full bg-purple-500/20 px-2 py-0.5 text-[9px] font-bold text-purple-200">
                        {{ l.node_type }}
                      </span>
                    </div>
                    <h3 class="truncate text-xs font-black text-amber-100">{{ l.title }}</h3>
                    <p class="mt-0.5 text-[10px] text-amber-200/50">
                      Вопросов: {{ l.questions?.length || 0 }} · +{{ l.xp_reward || 100 }} XP
                    </p>
                  </div>
                </div>

                <!-- Действия над уроком -->
                <div class="mt-2.5 flex flex-wrap gap-1.5 border-t border-amber-800/30 pt-2">
                  <button
                    v-if="l.node_type === 'lesson'"
                    type="button"
                    class="rounded-lg border border-sky-500/40 bg-sky-950/40 px-2 py-1 text-[10px] font-bold text-sky-200 hover:bg-sky-900/50"
                    @click.stop="openPreview(l)"
                  >
                    👁️ Тест
                  </button>
                  <button
                    type="button"
                    class="rounded-lg border border-amber-600/40 bg-amber-950/40 px-2 py-1 text-[10px] font-bold text-amber-200 hover:bg-amber-900/50"
                    @click.stop="duplicateLesson(l)"
                  >
                    📄 Копия
                  </button>
                  <button
                    type="button"
                    class="rounded-lg border border-red-500/35 bg-red-950/30 px-2 py-1 text-[10px] font-bold text-red-300 hover:bg-red-900/50"
                    @click.stop="deleteLesson(l)"
                  >
                    🗑️ Удалить
                  </button>
                </div>
              </div>
            </div>
          </aside>

          <!-- Правая колонка: полный ручной редактор урока и вопросов -->
          <div class="space-y-6">
            <div class="rounded-3xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.94),rgba(16,10,5,0.97))] p-5 sm:p-7 shadow-xl">
              <div class="mb-5 flex flex-wrap items-center justify-between gap-3 border-b border-amber-800/40 pb-4">
                <div>
                  <span class="text-[10px] font-black uppercase tracking-widest text-amber-400">
                    {{ editingLesson.id ? `Редактирование урока ID #${editingLesson.id}` : 'Новый урок' }}
                  </span>
                  <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-100">
                    {{ editingLesson.title || 'Без названия' }}
                  </h2>
                </div>

                <div class="flex flex-wrap items-center gap-2">
                  <button
                    v-if="editingLesson.id && editingLesson.node_type === 'lesson'"
                    type="button"
                    class="flex items-center gap-1.5 rounded-xl border border-purple-400/55 bg-purple-950/60 px-3.5 py-2 text-xs font-bold text-purple-200 transition hover:bg-purple-900/70"
                    @click="openPreview(editingLesson)"
                  >
                    <span>👁️</span>
                    <span>Тестировать урок</span>
                  </button>

                  <button
                    type="button"
                    class="flex items-center gap-2 rounded-xl border border-amber-300 bg-gradient-to-r from-amber-600 to-amber-500 px-5 py-2 font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-950 shadow transition hover:brightness-110 disabled:opacity-50"
                    :disabled="isSaving"
                    @click="saveLesson"
                  >
                    <span>{{ isSaving ? '⏳' : '💾' }}</span>
                    <span>{{ isSaving ? 'Сохранение...' : 'Сохранить урок' }}</span>
                  </button>
                </div>
              </div>

              <!-- Метаданные урока -->
              <div class="grid grid-cols-1 gap-4 sm:grid-cols-4">
                <div class="sm:col-span-2">
                  <label class="mb-1 block text-[11px] font-bold text-amber-200">Название темы</label>
                  <input
                    v-model="editingLesson.title"
                    type="text"
                    class="w-full rounded-xl border border-amber-700/60 bg-black/45 px-3.5 py-2.5 text-sm font-bold text-amber-100 outline-none focus:border-amber-400"
                    placeholder="Название урока..."
                  />
                </div>

                <div>
                  <label class="mb-1 block text-[11px] font-bold text-amber-200">Уровень CEFR</label>
                  <select
                    v-model="editingLesson.level"
                    class="w-full rounded-xl border border-amber-700/60 bg-black/80 px-3 py-2.5 text-sm font-bold text-amber-100 outline-none focus:border-amber-400"
                  >
                    <option v-for="lvl in LEVELS" :key="lvl" :value="lvl">{{ lvl }}</option>
                  </select>
                </div>

                <div class="grid grid-cols-2 gap-2">
                  <div>
                    <label class="mb-1 block text-[11px] font-bold text-amber-200">Порядок</label>
                    <input
                      v-model.number="editingLesson.order_index"
                      type="number"
                      min="1"
                      class="w-full rounded-xl border border-amber-700/60 bg-black/45 px-3 py-2.5 text-sm font-bold text-amber-100 outline-none focus:border-amber-400"
                    />
                  </div>
                  <div>
                    <label class="mb-1 block text-[11px] font-bold text-amber-200">XP</label>
                    <input
                      v-model.number="editingLesson.xp_reward"
                      type="number"
                      min="20"
                      max="1000"
                      class="w-full rounded-xl border border-amber-700/60 bg-black/45 px-3 py-2.5 text-sm font-bold text-amber-100 outline-none focus:border-amber-400"
                    />
                  </div>
                </div>

                <div class="sm:col-span-3">
                  <label class="mb-1 block text-[11px] font-bold text-amber-200">Описание урока (на карточке дорожки)</label>
                  <input
                    v-model="editingLesson.description"
                    type="text"
                    class="w-full rounded-xl border border-amber-700/60 bg-black/45 px-3.5 py-2 text-xs text-amber-100 outline-none focus:border-amber-400"
                    placeholder="Кратко опишите грамматическую цель темы..."
                  />
                </div>

                <div class="flex items-end">
                  <label class="flex w-full cursor-pointer items-center justify-between rounded-xl border border-amber-700/50 bg-black/40 px-3.5 py-2.5">
                    <span class="text-xs font-bold" :class="editingLesson.is_published ? 'text-emerald-300' : 'text-amber-200/60'">
                      {{ editingLesson.is_published ? 'Опубликован' : 'Черновик' }}
                    </span>
                    <input v-model="editingLesson.is_published" type="checkbox" class="h-4 w-4 accent-emerald-500" />
                  </label>
                </div>

                <div class="sm:col-span-4">
                  <label class="mb-1 block text-[11px] font-bold text-amber-200">Грамматическая теория (theory_text — видна в кнопке «Теория»)</label>
                  <textarea
                    v-model="editingLesson.theory_text"
                    rows="3"
                    class="w-full rounded-xl border border-amber-700/60 bg-black/45 p-3 text-xs text-amber-100 outline-none focus:border-amber-400"
                    placeholder="Правило темы, таблицы и примеры..."
                  ></textarea>
                </div>
              </div>
            </div>

            <!-- ═══ КОНСТРУКТОР ВОПРОСОВ (ВСЕ 6 ТИПОВ + MP3 + EDGE-TTS) ═══ -->
            <div class="rounded-3xl border border-amber-600/40 bg-[linear-gradient(180deg,rgba(35,21,11,0.94),rgba(16,10,5,0.97))] p-5 sm:p-7 shadow-xl">
              <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h3 class="font-['Cinzel',serif] text-base font-black text-amber-200">
                    🧩 Вопросы урока ({{ editingLesson.questions.length }})
                  </h3>
                  <p class="text-[11px] text-amber-200/55">
                    Поддержка 6 типов заданий, сложности 1–5, объяснений для гоблина и генератора речи TTS.
                  </p>
                </div>

                <div class="flex flex-wrap items-center gap-2">
                  <button
                    v-if="selectedQuestionIndices.length > 0"
                    type="button"
                    class="rounded-xl border border-red-400/50 bg-red-950/60 px-3 py-1.5 text-xs font-bold text-red-200 hover:bg-red-900/70"
                    @click="batchDeleteQuestions"
                  >
                    🗑️ Удалить выбранные ({{ selectedQuestionIndices.length }})
                  </button>
                  <button
                    type="button"
                    class="rounded-xl border border-amber-400/60 bg-amber-950/60 px-3.5 py-1.5 text-xs font-bold text-amber-200 hover:bg-amber-900"
                    @click="addQuestion"
                  >
                    + Добавить вопрос
                  </button>
                </div>
              </div>

              <div class="space-y-4">
                <div
                  v-for="(q, idx) in editingLesson.questions"
                  :key="q._uid"
                  :id="`editor-q-${q.id || idx}`"
                  class="rounded-2xl border p-4 sm:p-5 transition"
                  :class="
                    highlightedQuestionId && q.id === highlightedQuestionId
                      ? 'border-amber-300 bg-amber-950/45 shadow-[0_0_24px_rgba(245,158,11,0.35)]'
                      : 'border-amber-700/50 bg-black/40'
                  "
                >
                  <!-- Заголовок вопроса + Порядок + Сложность + Пакетный выбор -->
                  <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
                    <div class="flex items-center gap-2.5">
                      <input
                        v-model="selectedQuestionIndices"
                        type="checkbox"
                        :value="idx"
                        class="h-4 w-4 accent-amber-500"
                        title="Выбрать для пакетного удаления"
                      />
                      <span class="font-['Cinzel',serif] text-xs font-black text-amber-300">
                        Вопрос #{{ idx + 1 }}
                      </span>
                      <span class="text-[10px] text-amber-400/70">
                        {{ '★'.repeat(q.difficulty || 1) }}
                      </span>
                    </div>

                    <div class="flex flex-wrap items-center gap-1.5">
                      <select
                        v-model="q.question_type"
                        class="rounded-lg border border-amber-700/60 bg-black/80 px-2.5 py-1 text-xs font-bold text-amber-200 outline-none"
                        @change="onQuestionTypeChanged(q)"
                      >
                        <option value="choice">🎯 Choice (Выбор)</option>
                        <option value="builder">🧩 Builder (Сборка с дистракторами)</option>
                        <option value="translation">✍️ Translation (Перевод фразы)</option>
                        <option value="qa">💬 QA (Понимание текста/диалога)</option>
                        <option value="match">🔗 Match (Сопоставление пар)</option>
                        <option value="listening">🎧 Listening (Аудирование)</option>
                      </select>

                      <select
                        v-model.number="q.difficulty"
                        class="rounded-lg border border-amber-700/60 bg-black/80 px-2 py-1 text-xs font-bold text-amber-300 outline-none"
                        title="Сложность от 1 до 5"
                      >
                        <option :value="1">Сл. 1 ★</option>
                        <option :value="2">Сл. 2 ★★</option>
                        <option :value="3">Сл. 3 ★★★</option>
                        <option :value="4">Сл. 4 ★★★★</option>
                        <option :value="5">Сл. 5 ★★★★★</option>
                      </select>

                      <button
                        type="button"
                        class="rounded-lg border border-amber-700/40 px-2 py-1 text-xs text-amber-300 hover:border-amber-400 disabled:opacity-30"
                        :disabled="idx === 0"
                        title="Переместить выше"
                        @click="moveQuestion(idx, -1)"
                      >
                        ↑
                      </button>
                      <button
                        type="button"
                        class="rounded-lg border border-amber-700/40 px-2 py-1 text-xs text-amber-300 hover:border-amber-400 disabled:opacity-30"
                        :disabled="idx === editingLesson.questions.length - 1"
                        title="Переместить ниже"
                        @click="moveQuestion(idx, 1)"
                      >
                        ↓
                      </button>
                      <button
                        type="button"
                        class="rounded-lg border border-red-500/35 px-2 py-1 text-xs text-red-300 hover:bg-red-950/60"
                        title="Удалить вопрос"
                        @click="removeQuestion(idx)"
                      >
                        ✕
                      </button>
                    </div>
                  </div>

                  <!-- Формулировка -->
                  <div class="mb-3">
                    <label class="mb-1 block text-[10px] font-bold text-amber-200/75">Текст задания (prompt)</label>
                    <input
                      v-model="q.prompt"
                      type="text"
                      class="w-full rounded-xl border border-amber-700/50 bg-black/50 px-3 py-2 text-xs sm:text-sm text-amber-100 outline-none focus:border-amber-400"
                      placeholder="Сформулируйте вопрос..."
                    />
                  </div>

                  <!-- CHOICE -->
                  <div v-if="q.question_type === 'choice'" class="space-y-2.5">
                    <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
                      <input
                        v-for="optIdx in 4"
                        :key="optIdx"
                        v-model="q.optionsList[optIdx - 1]"
                        type="text"
                        class="rounded-xl border border-amber-800/60 bg-black/45 px-3 py-1.5 text-xs text-amber-100 outline-none focus:border-amber-400"
                        :placeholder="`Вариант ${optIdx}`"
                      />
                    </div>
                    <input
                      v-model="q.correct_answer"
                      type="text"
                      class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3 py-2 text-xs font-bold text-emerald-300 outline-none"
                      placeholder="Правильный ответ (точное совпадение с одним из вариантов)"
                    />
                  </div>

                  <!-- BUILDER -->
                  <div v-else-if="q.question_type === 'builder'" class="space-y-2.5">
                    <input
                      v-model="q.correct_answer"
                      type="text"
                      class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3 py-2 text-xs font-bold text-emerald-300 outline-none"
                      placeholder="Эталонная фраза (например: If I were you I would agree)"
                    />
                    <input
                      v-model="q.optionsStr"
                      type="text"
                      class="w-full rounded-xl border border-amber-700/60 bg-black/50 px-3 py-2 text-xs text-amber-100 outline-none"
                      placeholder="Токены + лишние дистракторы через запятую (If, I, were, you, would, agree, will, was)"
                    />
                  </div>

                  <!-- TRANSLATION -->
                  <div v-else-if="['translation', 'spelling', 'writing'].includes(q.question_type)" class="space-y-2.5">
                    <div class="grid grid-cols-1 gap-2 sm:grid-cols-3">
                      <select
                        v-model="q.direction"
                        class="rounded-xl border border-amber-700/60 bg-black/80 px-3 py-2 text-xs font-bold text-amber-200 outline-none"
                      >
                        <option value="RU -> EN">RU → EN</option>
                        <option value="EN -> RU">EN → RU</option>
                      </select>
                      <input
                        v-model="q.hintText"
                        type="text"
                        class="sm:col-span-2 rounded-xl border border-amber-700/50 bg-black/50 px-3 py-2 text-xs text-amber-100 outline-none"
                        placeholder="Подсказка (опционально)"
                      />
                    </div>
                    <input
                      v-model="q.correct_answer"
                      type="text"
                      class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3 py-2 text-xs font-bold text-emerald-300 outline-none"
                      placeholder="Эталонный перевод..."
                    />
                  </div>

                  <!-- QA / DIALOGUE -->
                  <div v-else-if="['qa', 'dialogue'].includes(q.question_type)" class="space-y-2.5">
                    <textarea
                      v-model="q.passage"
                      rows="2"
                      class="w-full rounded-xl border border-amber-700/50 bg-black/50 p-2.5 text-xs text-amber-100 outline-none"
                      placeholder="Абзац текста или реплика диалога для вопроса..."
                    ></textarea>
                    <input
                      v-model="q.optionsStr"
                      type="text"
                      class="w-full rounded-xl border border-amber-700/50 bg-black/50 px-3 py-2 text-xs text-amber-100 outline-none"
                      placeholder="Варианты через запятую (оставьте пустым для открытого текстового ответа)"
                    />
                    <input
                      v-model="q.correct_answer"
                      type="text"
                      class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3 py-2 text-xs font-bold text-emerald-300 outline-none"
                      placeholder="Эталонный ответ"
                    />
                  </div>

                  <!-- MATCH -->
                  <div v-else-if="q.question_type === 'match'" class="space-y-2">
                    <textarea
                      v-model="q.matchPairsStr"
                      rows="2"
                      class="w-full rounded-xl border border-emerald-600/60 bg-black/50 p-2.5 text-xs text-emerald-200 outline-none"
                      placeholder="Пары «Слово:Перевод» через запятую (Give up:Сдаться, Figure out:Выяснить)"
                    ></textarea>
                  </div>

                  <!-- LISTENING (Upload MP3 + Generate TTS via edge-tts) -->
                  <div v-else-if="q.question_type === 'listening'" class="space-y-3 rounded-xl border border-amber-700/40 bg-black/30 p-3.5">
                    <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
                      <select
                        v-model="q.listeningMode"
                        class="rounded-xl border border-amber-700/60 bg-black/80 px-3 py-2 text-xs font-bold text-amber-200 outline-none"
                      >
                        <option value="dictation">🎧 Диктант (ввод услышанной фразы)</option>
                        <option value="comprehension">🧠 На понимание (выбор из вариантов)</option>
                      </select>

                      <select
                        v-model="q.ttsVoice"
                        class="rounded-xl border border-amber-700/60 bg-black/80 px-3 py-2 text-xs font-bold text-amber-200 outline-none"
                      >
                        <option value="en-US-GuyNeural">🇺🇸 US Male (GuyNeural)</option>
                        <option value="en-US-JennyNeural">🇺🇸 US Female (JennyNeural)</option>
                        <option value="en-GB-SoniaNeural">🇬🇧 UK Female (SoniaNeural)</option>
                        <option value="en-GB-RyanNeural">🇬🇧 UK Male (RyanNeural)</option>
                      </select>
                    </div>

                    <div>
                      <label class="mb-1 block text-[10px] font-bold text-amber-200/75">
                        {{ q.listeningMode === 'comprehension' ? 'Текст озвучки (audio_script):' : 'Эталонный текст фразы (для озвучки и проверки):' }}
                      </label>
                      <input
                        v-model="q.ttsText"
                        type="text"
                        class="w-full rounded-xl border border-amber-700/50 bg-black/50 px-3 py-2 text-xs text-amber-100 outline-none"
                        placeholder="Введите английскую фразу для озвучивания..."
                      />
                    </div>

                    <div v-if="q.listeningMode === 'comprehension'" class="space-y-2">
                      <input
                        v-model="q.optionsStr"
                        type="text"
                        class="w-full rounded-xl border border-amber-700/50 bg-black/50 px-3 py-2 text-xs text-amber-100 outline-none"
                        placeholder="Варианты ответа через запятую..."
                      />
                    </div>

                    <div>
                      <label class="mb-1 block text-[10px] font-bold text-emerald-300/85">Эталонный ответ (correct_answer):</label>
                      <input
                        v-model="q.correct_answer"
                        type="text"
                        class="w-full rounded-xl border border-emerald-600/60 bg-black/50 px-3 py-2 text-xs font-bold text-emerald-300 outline-none"
                        placeholder="Точный ответ ученика..."
                      />
                    </div>

                    <!-- Кнопки: Загрузить свой MP3 ИЛИ Сгенерировать озвучку (TTS) -->
                    <div class="flex flex-wrap items-center gap-2 pt-1">
                      <button
                        type="button"
                        class="flex items-center gap-1.5 rounded-xl border border-amber-400/60 bg-amber-500/20 px-3 py-1.5 text-xs font-bold text-amber-200 transition hover:bg-amber-500/35 disabled:opacity-50"
                        :disabled="q._generatingTts"
                        @click="generateTtsForQuestion(q)"
                      >
                        <span>{{ q._generatingTts ? '⏳' : '🎙️' }}</span>
                        <span>{{ q._generatingTts ? 'Синтез речи...' : 'Сгенерировать озвучку (TTS)' }}</span>
                      </button>

                      <label class="cursor-pointer rounded-xl border border-sky-500/45 bg-sky-950/50 px-3 py-1.5 text-xs font-bold text-sky-200 transition hover:bg-sky-900/60">
                        <span>📤 Загрузить MP3</span>
                        <input type="file" accept="audio/mp3,.mp3" class="hidden" @change="(e) => uploadMp3ForQuestion(e, q)" />
                      </label>

                      <input
                        v-model="q.audio_url"
                        type="text"
                        class="min-w-[180px] flex-1 rounded-xl border border-amber-800/50 bg-black/50 px-3 py-1.5 font-mono text-[11px] text-amber-300 outline-none"
                        placeholder="/static/audio/..."
                      />
                    </div>

                    <audio v-if="q.audio_url" :src="resolveAudioSrc(q.audio_url)" controls class="h-8 w-full"></audio>
                  </div>

                  <!-- Объяснение ответа для гоблина (общее для всех типов) -->
                  <div class="mt-3">
                    <label class="mb-1 block text-[10px] font-bold text-amber-200/75">Объяснение правила для гоблина (explanation)</label>
                    <input
                      v-model="q.explanation"
                      type="text"
                      class="w-full rounded-xl border border-amber-800/50 bg-black/45 px-3 py-1.5 text-xs text-amber-100/85 outline-none focus:border-amber-400"
                      placeholder="Краткое пояснение, которое Гримток покажет ученику..."
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- ═════════════════════════════════════════════════════════════
           РАЗДЕЛ 2: АНАЛИТИКА И «ПРОБЛЕМНЫЕ ВОПРОСЫ»
           ═════════════════════════════════════════════════════════════ -->
      <section v-else-if="activeTab === 'analytics'" class="space-y-6">
        <div v-if="analytics" class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div class="rounded-3xl border border-amber-600/40 bg-black/40 p-6">
            <p class="text-[10px] font-black uppercase tracking-wider text-amber-400">Всего студентов</p>
            <p class="mt-2 font-['Cinzel',serif] text-3xl font-black text-amber-100">{{ analytics.total_students }}</p>
          </div>
          <div class="rounded-3xl border border-emerald-600/40 bg-black/40 p-6">
            <p class="text-[10px] font-black uppercase tracking-wider text-emerald-400">Активны за 7 дней</p>
            <p class="mt-2 font-['Cinzel',serif] text-3xl font-black text-emerald-200">{{ analytics.active_last_7_days }}</p>
          </div>
          <div class="rounded-3xl border border-sky-600/40 bg-black/40 p-6">
            <p class="text-[10px] font-black uppercase tracking-wider text-sky-400">Средний XP</p>
            <p class="mt-2 font-['Cinzel',serif] text-3xl font-black text-sky-200">{{ analytics.average_xp }}</p>
          </div>
          <div class="rounded-3xl border border-purple-600/40 bg-black/40 p-6">
            <p class="text-[10px] font-black uppercase tracking-wider text-purple-300">Уроков опубликовано</p>
            <p class="mt-2 font-['Cinzel',serif] text-3xl font-black text-purple-200">
              {{ analytics.published_lessons }} / {{ analytics.total_lessons }}
            </p>
          </div>
        </div>

        <!-- Статистика по уровням A1–C2 -->
        <div v-if="analytics?.level_stats" class="rounded-3xl border border-amber-600/40 bg-black/40 p-6">
          <h2 class="mb-4 font-['Cinzel',serif] text-lg font-black text-amber-200">Точность и прохождения по уровням A1–C2</h2>
          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <div
              v-for="ls in analytics.level_stats"
              :key="ls.level"
              class="rounded-2xl border border-amber-700/40 bg-black/45 p-4"
            >
              <div class="flex items-center justify-between">
                <span class="font-['Cinzel',serif] text-lg font-black text-amber-300">{{ ls.level }}</span>
                <span class="text-xs font-bold text-emerald-300">{{ ls.accuracy_percent }}% точность</span>
              </div>
              <p class="mt-1 text-[11px] text-amber-200/60">
                Уроков: {{ ls.published_count }}/{{ ls.lessons_count }} · Прохождений: {{ ls.completions }} · Ответов: {{ ls.attempts }}
              </p>
              <div class="mt-2.5 h-2 w-full overflow-hidden rounded-full bg-black/70">
                <div class="h-full rounded-full bg-gradient-to-r from-amber-600 to-emerald-400" :style="{ width: `${ls.accuracy_percent}%` }"></div>
              </div>
            </div>
          </div>
        </div>

        <!-- Топ самых сложных вопросов -->
        <div v-if="analytics?.hardest_questions" class="rounded-3xl border border-red-500/35 bg-black/40 p-6">
          <h2 class="mb-4 font-['Cinzel',serif] text-lg font-black text-red-200">
            🔥 Топ самых сложных вопросов (чаще всего ошибаются)
          </h2>
          <div class="space-y-3">
            <div
              v-for="hq in analytics.hardest_questions"
              :key="hq.question_id"
              class="flex flex-col gap-3 rounded-2xl border border-amber-800/45 bg-black/45 p-4 sm:flex-row sm:items-center sm:justify-between"
            >
              <div class="min-w-0 flex-1">
                <div class="flex flex-wrap items-center gap-2 text-[10px] font-bold">
                  <span class="rounded bg-amber-500/20 px-2 py-0.5 text-amber-300">{{ hq.level }}</span>
                  <span class="text-amber-200/60">{{ hq.lesson_title }}</span>
                  <span class="rounded bg-red-500/20 px-2 py-0.5 text-red-300">
                    Ошибок: {{ hq.times_wrong }} / {{ hq.times_answered }} ({{ hq.error_rate }}%)
                  </span>
                </div>
                <p class="mt-1 text-xs font-bold text-amber-100">{{ hq.prompt }}</p>
              </div>
              <button
                type="button"
                class="shrink-0 rounded-xl border border-amber-400/50 bg-amber-500/20 px-3.5 py-2 text-xs font-bold text-amber-200 transition hover:bg-amber-500/35"
                @click="jumpToQuestionEditor(hq)"
              >
                ✏️ Редактировать вопрос
              </button>
            </div>
          </div>
        </div>
      </section>

      <!-- ═════════════════════════════════════════════════════════════
           РАЗДЕЛ 3: УПРАВЛЕНИЕ УЧЕНИКАМИ
           ═════════════════════════════════════════════════════════════ -->
      <section v-else-if="activeTab === 'students'" class="space-y-6">
        <div class="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-amber-700/40 bg-black/40 p-4">
          <input
            v-model="studentSearch"
            type="text"
            class="min-w-[220px] flex-1 rounded-xl border border-amber-700/50 bg-black/50 px-4 py-2 text-xs text-amber-100 outline-none focus:border-amber-400"
            placeholder="Поиск ученика по имени или email..."
            @input="fetchStudents"
          />
          <div class="flex items-center gap-2">
            <select
              v-model="studentSort"
              class="rounded-xl border border-amber-700/60 bg-black/80 px-3 py-2 text-xs font-bold text-amber-200 outline-none"
              @change="fetchStudents"
            >
              <option value="xp">Сортировка: XP</option>
              <option value="streak_days">Сортировка: Стрик</option>
              <option value="completed_count">Сортировка: Пройдено уроков</option>
            </select>
            <button
              type="button"
              class="rounded-xl border border-amber-700/50 bg-black/50 px-3 py-2 text-xs font-bold text-amber-200"
              @click="toggleStudentOrder"
            >
              {{ studentOrder === 'desc' ? '⬇ Убыв.' : '⬆ Возр.' }}
            </button>
          </div>
        </div>

        <div class="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div
            v-for="st in studentsList"
            :key="st.id"
            class="flex flex-col justify-between rounded-2xl border border-amber-700/45 bg-black/45 p-5"
          >
            <div class="flex items-start justify-between gap-3">
              <div>
                <h3 class="font-['Cinzel',serif] text-base font-black text-amber-100">{{ st.username || st.email }}</h3>
                <p class="text-[11px] text-amber-200/55">{{ st.email }}</p>
              </div>
              <div class="flex gap-1.5 text-[11px] font-bold">
                <span class="rounded-full bg-amber-950/70 px-2.5 py-0.5 text-amber-300">⭐ {{ st.xp }}</span>
                <span class="rounded-full bg-red-950/70 px-2.5 py-0.5 text-red-300">❤️ {{ st.lives }}/5</span>
                <span class="rounded-full bg-orange-950/70 px-2.5 py-0.5 text-orange-300">🔥 {{ st.streak_days }}</span>
              </div>
            </div>

            <div class="mt-3 flex flex-wrap gap-1.5">
              <span
                v-for="lvl in LEVELS"
                :key="lvl"
                class="rounded-lg border border-amber-800/40 bg-black/40 px-2 py-0.5 text-[10px] font-bold text-amber-200/80"
              >
                {{ lvl }}: {{ st.level_progress?.[lvl]?.completed || 0 }}/{{ st.level_progress?.[lvl]?.total || 6 }}
              </span>
            </div>

            <div class="mt-4 flex flex-wrap gap-2 border-t border-amber-800/35 pt-3">
              <button
                type="button"
                class="rounded-xl border border-amber-400/50 bg-amber-500/20 px-3 py-1.5 text-[11px] font-bold text-amber-200 hover:bg-amber-500/35"
                @click="rewardStudent(st, 50, false)"
              >
                +50 XP
              </button>
              <button
                type="button"
                class="rounded-xl border border-emerald-400/50 bg-emerald-500/20 px-3 py-1.5 text-[11px] font-bold text-emerald-200 hover:bg-emerald-500/35"
                @click="rewardStudent(st, 0, true)"
              >
                ❤️ Восстановить жизни (5/5)
              </button>
              <button
                type="button"
                class="ml-auto rounded-xl border border-sky-400/40 bg-sky-950/50 px-3 py-1.5 text-[11px] font-bold text-sky-200 hover:bg-sky-900/60"
                @click="selectedStudentCard = st"
              >
                Карточка ученика
              </button>
            </div>
          </div>
        </div>
      </section>

      <!-- ═════════════════════════════════════════════════════════════
           РАЗДЕЛ 4: ОБЪЯВЛЕНИЕ В ТАВЕРНЕ (БАННЕР ДНЯ)
           ═════════════════════════════════════════════════════════════ -->
      <section v-else-if="activeTab === 'announcement'" class="mx-auto max-w-3xl rounded-3xl border border-amber-600/40 bg-black/45 p-6 sm:p-8 shadow-xl">
        <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-200 mb-2">
          📢 Объявление в таверне (Баннер дня)
        </h2>
        <p class="text-xs text-amber-200/60 mb-5">
          Отображается на главной странице в компактной закрываемой плашке у всех студентов.
        </p>

        <div class="space-y-4">
          <div>
            <label class="mb-1 block text-xs font-bold text-amber-200">Заголовок</label>
            <input
              v-model="announcementForm.title"
              type="text"
              class="w-full rounded-xl border border-amber-700/60 bg-black/50 px-4 py-2.5 text-sm font-bold text-amber-100 outline-none focus:border-amber-400"
            />
          </div>
          <div>
            <label class="mb-1 block text-xs font-bold text-amber-200">Текст объявления</label>
            <textarea
              v-model="announcementForm.message"
              rows="3"
              class="w-full rounded-xl border border-amber-700/60 bg-black/50 p-3.5 text-sm text-amber-100 outline-none focus:border-amber-400"
              placeholder="Например: Сегодня контрольная по Conditionals — пройдите урок 2 уровня B1!"
            ></textarea>
          </div>
          <label class="flex items-center gap-2 text-xs font-bold text-amber-200">
            <input v-model="announcementForm.is_active" type="checkbox" class="h-4 w-4 accent-amber-500" />
            <span>Показывать объявление студентам на главной странице</span>
          </label>
          <button
            type="button"
            class="rounded-xl border border-amber-300 bg-gradient-to-r from-amber-600 to-amber-500 px-6 py-2.5 font-['Cinzel',serif] text-xs font-black uppercase tracking-wider text-amber-950 shadow hover:brightness-110"
            @click="saveAnnouncement"
          >
            💾 Опубликовать объявление
          </button>
        </div>
      </section>

      <!-- ═════════════════════════════════════════════════════════════
           РАЗДЕЛ 5: ИМПОРТ / ЭКСПОРТ КУРСА В JSON
           ═════════════════════════════════════════════════════════════ -->
      <section v-else-if="activeTab === 'io'" class="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div class="rounded-3xl border border-amber-600/40 bg-black/45 p-6 shadow-xl space-y-4">
          <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-200">⬇️ Экспорт курсов в JSON</h2>
          <p class="text-xs text-amber-200/60">Скачайте резервную копию выбранного уровня или всех курсов A1–C2.</p>
          <div class="flex flex-wrap gap-2">
            <select v-model="exportLevel" class="rounded-xl border border-amber-700/60 bg-black/80 px-3 py-2 text-xs font-bold text-amber-200">
              <option value="">Все уровни (A1–C2)</option>
              <option v-for="lvl in LEVELS" :key="lvl" :value="lvl">Только {{ lvl }}</option>
            </select>
            <button
              type="button"
              class="rounded-xl border border-amber-400 bg-amber-500 px-4 py-2 text-xs font-black uppercase text-amber-950 hover:brightness-110"
              @click="exportCourseJson"
            >
              Скачать JSON
            </button>
          </div>
          <pre v-if="exportedPreview" class="max-h-64 overflow-auto rounded-xl border border-amber-800/40 bg-black/60 p-3 text-[10px] text-emerald-300">{{ exportedPreview }}</pre>
        </div>

        <div class="rounded-3xl border border-amber-600/40 bg-black/45 p-6 shadow-xl space-y-4">
          <h2 class="font-['Cinzel',serif] text-lg font-black text-amber-200">⬆️ Импорт курсов из JSON</h2>
          <p class="text-xs text-amber-200/60">Вставьте JSON (формат экспорта с массивом `lessons`) или загрузите файл.</p>
          <input type="file" accept=".json,application/json" class="text-xs text-amber-200" @change="handleJsonFileUpload" />
          <textarea
            v-model="importJsonText"
            rows="7"
            class="w-full rounded-xl border border-amber-700/60 bg-black/60 p-3 font-mono text-[11px] text-amber-100 outline-none focus:border-amber-400"
            placeholder='{"lessons": [{"title": "...", "level": "B1", "questions": [...]}]}'
          ></textarea>
          <button
            type="button"
            class="rounded-xl border border-emerald-400/60 bg-emerald-600/30 px-5 py-2 text-xs font-black uppercase text-emerald-200 hover:bg-emerald-600/45"
            @click="importCourseJson"
          >
            Импортировать в БД
          </button>
        </div>
      </section>
    </template>

    <!-- Модалка карточки ученика -->
    <Teleport to="body">
      <div
        v-if="selectedStudentCard"
        class="fixed inset-0 z-[200] flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm"
        @click.self="selectedStudentCard = null"
      >
        <div class="w-full max-w-md rounded-3xl border border-amber-500/50 bg-[linear-gradient(180deg,#24160c,#0d0704)] p-6 text-amber-50 shadow-2xl">
          <div class="flex items-start justify-between">
            <div>
              <h3 class="font-['Cinzel',serif] text-lg font-black text-amber-100">{{ selectedStudentCard.username }}</h3>
              <p class="text-xs text-amber-200/60">{{ selectedStudentCard.email }}</p>
            </div>
            <button type="button" class="text-amber-300" @click="selectedStudentCard = null">✕</button>
          </div>
          <div class="mt-4 grid grid-cols-3 gap-2 text-center">
            <div class="rounded-xl border border-amber-700/40 bg-black/40 p-3">
              <p class="text-lg font-black text-amber-300">{{ selectedStudentCard.xp }}</p>
              <p class="text-[10px] text-amber-200/50">XP</p>
            </div>
            <div class="rounded-xl border border-amber-700/40 bg-black/40 p-3">
              <p class="text-lg font-black text-red-300">{{ selectedStudentCard.lives }}/5</p>
              <p class="text-[10px] text-amber-200/50">Жизни</p>
            </div>
            <div class="rounded-xl border border-amber-700/40 bg-black/40 p-3">
              <p class="text-lg font-black text-orange-300">{{ selectedStudentCard.streak_days }}</p>
              <p class="text-[10px] text-amber-200/50">Стрик</p>
            </div>
          </div>
          <div class="mt-4 space-y-2">
            <p class="text-xs font-bold text-amber-300">Прогресс по уровням CEFR:</p>
            <div v-for="lvl in LEVELS" :key="lvl" class="flex items-center gap-3 text-xs">
              <span class="w-8 font-black text-amber-200">{{ lvl }}</span>
              <div class="h-2 flex-1 overflow-hidden rounded-full bg-black/60">
                <div
                  class="h-full bg-emerald-400"
                  :style="{ width: `${Math.min(100, Math.round(((selectedStudentCard.level_progress?.[lvl]?.completed || 0) / Math.max(1, selectedStudentCard.level_progress?.[lvl]?.total || 6)) * 100))}%` }"
                ></div>
              </div>
              <span class="w-12 text-right text-[11px] tabular-nums text-amber-200/70">
                {{ selectedStudentCard.level_progress?.[lvl]?.completed || 0 }}/{{ selectedStudentCard.level_progress?.[lvl]?.total || 6 }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- ПРЕДПРОСМОТР УРОКА «ГЛАЗАМИ УЧЕНИКА» В НОВОЙ DUOLINGO-РАМКЕ -->
      <QuizScreen
        v-if="previewLesson"
        :lesson="previewLesson"
        :preview="true"
        @close="previewLesson = null"
      />
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import apiClient from '../api/axios'
import { useAuthStore } from '../stores/auth'
import QuizScreen from '../components/quiz/QuizScreen.vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const LEVELS = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
const tabs = [
  { id: 'courses', icon: '📚', label: 'Курсы A1–C2' },
  { id: 'analytics', icon: '📊', label: 'Аналитика' },
  { id: 'students', icon: '🎓', label: 'Ученики' },
  { id: 'announcement', icon: '📢', label: 'Объявление' },
  { id: 'io', icon: '📦', label: 'Импорт / Экспорт' }
]

const activeTab = ref('courses')
const selectedLevel = ref('A1')
const allLessons = ref([])
const isLoadingLessons = ref(false)
const isSaving = ref(false)
const statusMessage = ref('')
const statusIsError = ref(false)
const highlightedQuestionId = ref(null)
const selectedQuestionIndices = ref([])
const previewLesson = ref(null)

// Analytics & Students & Announcement & I/O
const analytics = ref(null)
const studentsList = ref([])
const studentSearch = ref('')
const studentSort = ref('xp')
const studentOrder = ref('desc')
const selectedStudentCard = ref(null)

const announcementForm = ref({
  title: 'Весть от трактирщика Гримтока',
  message: '',
  is_active: true
})

const exportLevel = ref('')
const exportedPreview = ref('')
const importJsonText = ref('')

let qUidCounter = 1

function makeEmptyQuestion(type = 'choice') {
  return {
    _uid: `q-${qUidCounter++}`,
    id: null,
    question_type: type,
    prompt: '',
    optionsList: ['', '', '', ''],
    optionsStr: '',
    matchPairsStr: '',
    passage: '',
    direction: 'RU -> EN',
    hintText: '',
    listeningMode: 'dictation',
    ttsVoice: 'en-US-GuyNeural',
    ttsText: '',
    audio_url: '',
    correct_answer: '',
    difficulty: 1,
    explanation: '',
    _generatingTts: false
  }
}

function makeEmptyLesson(level = selectedLevel.value, orderIndex = 1) {
  return {
    id: null,
    level,
    title: '',
    description: '',
    theory_text: '',
    order_index: orderIndex,
    xp_reward: 100,
    is_published: true,
    node_type: 'lesson',
    questions: [makeEmptyQuestion('choice')]
  }
}

const editingLesson = ref(makeEmptyLesson('A1', 1))

const filteredLevelLessons = computed(() => {
  return allLessons.value
    .filter((l) => l.level === selectedLevel.value)
    .sort((a, b) => (a.order_index || 1) - (b.order_index || 1))
})

function levelLessonsCount(lvl) {
  return allLessons.value.filter((l) => l.level === lvl && l.node_type === 'lesson').length
}

function showStatus(msg, isError = false) {
  statusMessage.value = msg
  statusIsError.value = isError
}

function hydrateQuestionForEditor(raw) {
  const qType = (raw.question_type || 'choice').toLowerCase()
  const opts = raw.options
  const base = makeEmptyQuestion(qType)
  base.id = raw.id || null
  base.prompt = raw.prompt || ''
  base.correct_answer = raw.correct_answer || ''
  base.difficulty = raw.difficulty || 1
  base.explanation = raw.explanation || ''
  base.audio_url = raw.audio_url || ''

  if (qType === 'choice') {
    const arr = Array.isArray(opts) ? opts.map(String) : ['', '', '', '']
    while (arr.length < 4) arr.push('')
    base.optionsList = arr.slice(0, 4)
  } else if (qType === 'builder') {
    base.optionsStr = Array.isArray(opts) ? opts.join(', ') : ''
  } else if (qType === 'match') {
    if (opts && typeof opts === 'object' && !Array.isArray(opts)) {
      base.matchPairsStr = Object.entries(opts).map(([k, v]) => `${k}:${v}`).join(', ')
    } else {
      base.matchPairsStr = raw.correct_answer || ''
    }
  } else if (['translation', 'spelling', 'writing'].includes(qType)) {
    if (opts && typeof opts === 'object' && !Array.isArray(opts)) {
      base.direction = opts.direction || 'RU -> EN'
      base.hintText = opts.hint || ''
    }
  } else if (['qa', 'dialogue'].includes(qType)) {
    if (opts && typeof opts === 'object' && !Array.isArray(opts)) {
      base.passage = opts.passage || ''
      base.optionsStr = Array.isArray(opts.choices) ? opts.choices.join(', ') : ''
    } else if (Array.isArray(opts)) {
      base.optionsStr = opts.join(', ')
    }
  } else if (qType === 'listening') {
    if (opts && typeof opts === 'object' && !Array.isArray(opts)) {
      base.listeningMode = opts.mode || (opts.choices?.length ? 'comprehension' : 'dictation')
      base.ttsVoice = opts.voice || 'en-US-GuyNeural'
      base.ttsText = opts.audio_script || raw.correct_answer || ''
      base.optionsStr = Array.isArray(opts.choices) ? opts.choices.join(', ') : ''
      base.audio_url = raw.audio_url || opts.audio_url || ''
    } else {
      base.ttsText = raw.correct_answer || ''
    }
  }
  return base
}

function serializeQuestionFromEditor(q, idx) {
  const type = q.question_type
  let options = []
  let correctAnswer = (q.correct_answer || '').trim()

  if (type === 'choice') {
    options = q.optionsList.map((s) => s.trim()).filter(Boolean)
  } else if (type === 'builder') {
    options = q.optionsStr.split(',').map((s) => s.trim()).filter(Boolean)
  } else if (type === 'match') {
    const dict = {}
    const pairs = []
    q.matchPairsStr.split(',').forEach((chunk) => {
      if (chunk.includes(':')) {
        const [k, v] = chunk.split(':', 2)
        if (k.trim() && v.trim()) {
          dict[k.trim()] = v.trim()
          pairs.push(`${k.trim()}:${v.trim()}`)
        }
      }
    })
    options = dict
    correctAnswer = pairs.join(',')
  } else if (['translation', 'spelling', 'writing'].includes(type)) {
    options = { direction: q.direction || 'RU -> EN', hint: q.hintText || '' }
  } else if (['qa', 'dialogue'].includes(type)) {
    const choices = q.optionsStr.split(',').map((s) => s.trim()).filter(Boolean)
    options = { passage: q.passage || '', choices }
  } else if (type === 'listening') {
    const choices = q.optionsStr.split(',').map((s) => s.trim()).filter(Boolean)
    options = {
      mode: q.listeningMode || 'dictation',
      voice: q.ttsVoice || 'en-US-GuyNeural',
      audio_url: q.audio_url || '',
      audio_script: q.ttsText || correctAnswer,
      ...(q.listeningMode === 'comprehension' ? { choices } : {})
    }
  }

  return {
    id: q.id || undefined,
    question_type: type,
    prompt: (q.prompt || '').trim() || 'Выполните задание',
    options,
    correct_answer: correctAnswer || 'answer',
    difficulty: Number(q.difficulty || 1),
    order_index: idx + 1,
    explanation: (q.explanation || '').trim(),
    audio_url: (q.audio_url || '').trim()
  }
}

async function fetchAllLessons() {
  if (!authStore.isTeacher) return
  isLoadingLessons.value = true
  try {
    const { data } = await apiClient.get('/api/teacher/lessons')
    allLessons.value = Array.isArray(data) ? data : []
    if (!editingLesson.value.id && filteredLevelLessons.value.length > 0) {
      selectLessonForEdit(filteredLevelLessons.value[0])
    }
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Не удалось загрузить курсы', true)
  } finally {
    isLoadingLessons.value = false
  }
}

function selectLevel(lvl) {
  selectedLevel.value = lvl
  selectedQuestionIndices.value = []
  const first = filteredLevelLessons.value.find((l) => l.node_type === 'lesson') || filteredLevelLessons.value[0]
  if (first) selectLessonForEdit(first)
  else startNewLesson()
}

function selectLessonForEdit(lesson) {
  selectedQuestionIndices.value = []
  editingLesson.value = {
    id: lesson.id,
    level: lesson.level,
    title: lesson.title,
    description: lesson.description || '',
    theory_text: lesson.theory_text || '',
    order_index: lesson.order_index || 1,
    xp_reward: lesson.xp_reward || 100,
    is_published: Boolean(lesson.is_published),
    node_type: lesson.node_type || 'lesson',
    questions: (lesson.questions || []).map(hydrateQuestionForEditor)
  }
}

function startNewLesson() {
  selectedQuestionIndices.value = []
  editingLesson.value = makeEmptyLesson(selectedLevel.value, (filteredLevelLessons.value?.length || 0) + 1)
}

function addQuestion() {
  editingLesson.value.questions.push(makeEmptyQuestion('choice'))
}

function removeQuestion(idx) {
  editingLesson.value.questions.splice(idx, 1)
  selectedQuestionIndices.value = []
}

function batchDeleteQuestions() {
  const toDelete = new Set(selectedQuestionIndices.value)
  editingLesson.value.questions = editingLesson.value.questions.filter((_, i) => !toDelete.has(i))
  selectedQuestionIndices.value = []
}

function moveQuestion(idx, delta) {
  const arr = editingLesson.value.questions
  const target = idx + delta
  if (target < 0 || target >= arr.length) return
  const [item] = arr.splice(idx, 1)
  arr.splice(target, 0, item)
}

function onQuestionTypeChanged(q) {
  if (q.question_type === 'listening' && !q.ttsVoice) q.ttsVoice = 'en-US-GuyNeural'
}

function resolveAudioSrc(url) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  const base = import.meta.env.VITE_API_URL || ''
  return base && url.startsWith('/static') ? `${base.replace(/\/$/, '')}${url}` : url
}

async function generateTtsForQuestion(q) {
  const text = (q.ttsText || q.correct_answer || '').trim()
  if (!text) {
    showStatus('Введите английский текст фразы для генерации озвучки!', true)
    return
  }
  q._generatingTts = true
  try {
    const { data } = await apiClient.post('/api/teacher/generate-tts', {
      text,
      voice: q.ttsVoice || 'en-US-GuyNeural'
    })
    q.audio_url = data.url
    showStatus(`Озвучка (${data.voice}) создана: ${data.filename}`)
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Ошибка генерации TTS', true)
  } finally {
    q._generatingTts = false
  }
}

async function uploadMp3ForQuestion(event, q) {
  const file = event.target.files?.[0]
  if (!file) return
  const formData = new FormData()
  formData.append('file', file)
  try {
    const { data } = await apiClient.post('/api/teacher/upload-audio', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    q.audio_url = data.url
    showStatus(`MP3 загружен: ${data.filename}`)
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Ошибка загрузки MP3', true)
  }
}

async function saveLesson() {
  if (!editingLesson.value.title.trim()) {
    showStatus('Укажите название темы урока!', true)
    return
  }
  isSaving.value = true
  try {
    const payload = {
      title: editingLesson.value.title,
      level: editingLesson.value.level,
      description: editingLesson.value.description,
      theory_text: editingLesson.value.theory_text,
      order_index: editingLesson.value.order_index,
      xp_reward: editingLesson.value.xp_reward,
      is_published: editingLesson.value.is_published,
      questions: editingLesson.value.questions.map(serializeQuestionFromEditor)
    }

    let data
    if (editingLesson.value.id) {
      const res = await apiClient.put(`/api/teacher/lessons/${editingLesson.value.id}`, payload)
      data = res.data
    } else {
      const res = await apiClient.post('/api/teacher/lessons', payload)
      data = res.data
    }

    await fetchAllLessons()
    const fresh = allLessons.value.find((item) => item.id === data.id)
    if (fresh) selectLessonForEdit(fresh)
    showStatus(data.message || 'Урок сохранён в БД!')
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Ошибка сохранения урока', true)
  } finally {
    isSaving.value = false
  }
}

async function duplicateLesson(lesson) {
  try {
    const { data } = await apiClient.post(`/api/teacher/lessons/${lesson.id}/duplicate`)
    await fetchAllLessons()
    const created = allLessons.value.find((item) => item.id === data.id)
    if (created) selectLessonForEdit(created)
    showStatus(data.message || 'Создана копия урока')
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Ошибка дублирования', true)
  }
}

async function deleteLesson(lesson) {
  if (!confirm(`Удалить урок «${lesson.title}»?`)) return
  try {
    await apiClient.delete(`/api/teacher/lessons/${lesson.id}`)
    await fetchAllLessons()
    if (editingLesson.value.id === lesson.id) startNewLesson()
    showStatus(`Урок «${lesson.title}» удалён`)
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Ошибка удаления', true)
  }
}

function openPreview(lesson) {
  previewLesson.value = lesson
}

// ── Аналитика ──────────────────────────────────────────────────────────
async function fetchAnalytics() {
  try {
    const { data } = await apiClient.get('/api/teacher/analytics')
    analytics.value = data
  } catch (err) {
    showStatus('Ошибка загрузки аналитики', true)
  }
}

async function jumpToQuestionEditor(hq) {
  selectedLevel.value = hq.level
  activeTab.value = 'courses'
  const targetLesson = allLessons.value.find((l) => l.id === hq.lesson_id)
  if (targetLesson) {
    selectLessonForEdit(targetLesson)
    highlightedQuestionId.value = hq.question_id
    await nextTick()
    const el = document.getElementById(`editor-q-${hq.question_id}`)
    el?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }
}

// ── Ученики ────────────────────────────────────────────────────────────
async function fetchStudents() {
  try {
    const { data } = await apiClient.get('/api/teacher/students', {
      params: {
        search: studentSearch.value || undefined,
        sort_by: studentSort.value,
        order: studentOrder.value
      }
    })
    studentsList.value = Array.isArray(data) ? data : []
  } catch {
    showStatus('Ошибка загрузки списка студентов', true)
  }
}

function toggleStudentOrder() {
  studentOrder.value = studentOrder.value === 'desc' ? 'asc' : 'desc'
  fetchStudents()
}

async function rewardStudent(st, bonusXp, restoreLives) {
  try {
    const { data } = await apiClient.post(`/api/teacher/students/${st.id}/reward`, {
      bonus_xp: bonusXp,
      restore_lives: restoreLives
    })
    showStatus(data.message)
    await fetchStudents()
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Ошибка обновления ученика', true)
  }
}

// ── Объявление ─────────────────────────────────────────────────────────
async function fetchAnnouncement() {
  try {
    const { data } = await apiClient.get('/api/teacher/announcement')
    if (data) {
      announcementForm.value = {
        title: data.title || 'Весть от трактирщика Гримтока',
        message: data.message || '',
        is_active: Boolean(data.is_active)
      }
    }
  } catch {}
}

async function saveAnnouncement() {
  if (!announcementForm.value.message.trim()) {
    showStatus('Введите текст объявления', true)
    return
  }
  try {
    const { data } = await apiClient.post('/api/teacher/announcement', announcementForm.value)
    showStatus(data.message || 'Объявление обновлено!')
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Ошибка публикации объявления', true)
  }
}

// ── Импорт / Экспорт JSON ──────────────────────────────────────────────
async function exportCourseJson() {
  try {
    const { data } = await apiClient.get('/api/teacher/export', {
      params: exportLevel.value ? { level: exportLevel.value } : undefined
    })
    const text = JSON.stringify(data, null, 2)
    exportedPreview.value = text
    const blob = new Blob([text], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `engtruck_${exportLevel.value || 'all_A1_C2'}.json`
    a.click()
    URL.revokeObjectURL(url)
    showStatus(`Экспортировано уроков: ${data.count}`)
  } catch (err) {
    showStatus('Ошибка экспорта', true)
  }
}

function handleJsonFileUpload(e) {
  const file = e.target.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    importJsonText.value = String(reader.result || '')
  }
  reader.readAsText(file)
}

async function importCourseJson() {
  try {
    const parsed = JSON.parse(importJsonText.value)
    const { data } = await apiClient.post('/api/teacher/import', parsed)
    showStatus(data.message || 'Импорт выполнен!')
    await fetchAllLessons()
  } catch (err) {
    showStatus(err.response?.data?.detail || 'Некорректный JSON или ошибка импорта', true)
  }
}

function switchTab(tabId) {
  activeTab.value = tabId
  router.replace({ query: { ...route.query, tab: tabId } })
  if (tabId === 'analytics') fetchAnalytics()
  if (tabId === 'students') fetchStudents()
  if (tabId === 'announcement') fetchAnnouncement()
}

watch(
  () => route.query,
  (q) => {
    if (q.tab && tabs.some((t) => t.id === q.tab)) {
      activeTab.value = q.tab
      if (q.tab === 'analytics') fetchAnalytics()
      if (q.tab === 'students') fetchStudents()
      if (q.tab === 'announcement') fetchAnnouncement()
    }
    if (q.level && LEVELS.includes(String(q.level).toUpperCase())) {
      selectLevel(String(q.level).toUpperCase())
    }
    if (q.action === 'new') {
      activeTab.value = 'courses'
      startNewLesson()
    }
  },
  { immediate: true }
)

onMounted(async () => {
  if (!authStore.isTeacher) return
  await fetchAllLessons()
  if (activeTab.value === 'analytics') fetchAnalytics()
  if (activeTab.value === 'students') fetchStudents()
  if (activeTab.value === 'announcement') fetchAnnouncement()
})
</script>
