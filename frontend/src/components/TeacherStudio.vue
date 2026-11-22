<template>
  <Transition name="studio-fade">
    <div
      class="fixed inset-0 z-[400] flex items-center justify-center p-4"
      style="background: rgba(3, 1, 1, 0.86); backdrop-filter: blur(8px);"
      @click.self="$emit('close')"
    >
      <div class="guild-table-window">
        <!-- ═══ GUILD TABLE HEADER ═══ -->
        <div class="guild-header">
          <div class="header-rivet hr-l"></div>
          <div class="header-rivet hr-r"></div>
          <div class="guild-title-box">
            <span class="guild-sigil">🔮</span>
            <div>
              <h2 class="guild-title">МАСТЕРСКАЯ АРХИМАГА</h2>
              <p class="guild-sub">Панель Учителя • Конструктор карт, квестов и управление гильдией</p>
            </div>
          </div>

          <div class="guild-header-actions">
            <span class="role-badge">
              <span class="role-icon">📜</span>
              {{ isTeacher ? 'Статус: Архимаг (Учитель)' : 'Гость гильдии' }}
            </span>
            <button class="guild-close-btn" @click="$emit('close')" title="Закрыть мастерскую">✕</button>
          </div>
        </div>

        <!-- ═══ MAIN WORKBENCH: 2 COLUMNS ═══ -->
        <div class="workbench-grid">
          <!-- ═══ LEFT: DECK BUILDER (КОНСТРУКТОР КОЛОД) ═══ -->
          <div class="workbench-panel deck-builder-panel">
            <div class="panel-header">
              <span class="panel-icon">🎴</span>
              <div>
                <h3 class="panel-title">СОЗДАНИЕ КОЛОДЫ КВЕСТОВ</h3>
                <p class="panel-sub">Выкуйте новую колоду карт и отправьте её на стол таверны</p>
              </div>
            </div>

            <form class="deck-form" @submit.prevent="saveDeck">
              <div class="form-row">
                <div class="form-group flex-1">
                  <label class="field-label">Название колоды (Урока)</label>
                  <input
                    v-model="deckForm.title"
                    type="text"
                    required
                    placeholder="Например: Заклинания Present Continuous"
                    class="guild-input"
                  />
                </div>

                <div class="form-group w-36">
                  <label class="field-label">Ранг (Уровень)</label>
                  <select v-model="deckForm.level" class="guild-input guild-select">
                    <option value="A1">A1 (Начальный)</option>
                    <option value="A2">A2 (Базовый)</option>
                    <option value="B1">B1 (Средний)</option>
                    <option value="B2">B2 (Продвинутый)</option>
                    <option value="C1">C1 (Магистр)</option>
                  </select>
                </div>
              </div>

              <!-- Questions / Cards inside the deck -->
              <div class="cards-deck-container">
                <div class="cards-deck-header">
                  <span class="deck-count-tag">
                    Свитков в колоде: <strong>{{ deckForm.questions.length }}</strong>
                  </span>
                  <div class="add-card-buttons">
                    <button type="button" class="btn-card-add" @click="addCard('choice')">
                      + Выбор (Choice)
                    </button>
                    <button type="button" class="btn-card-add" @click="addCard('builder')">
                      + Сборка (Builder)
                    </button>
                    <button type="button" class="btn-card-add" @click="addCard('match')">
                      + Связка (Match)
                    </button>
                  </div>
                </div>

                <!-- Scrollable list of cards being drafted -->
                <div class="deck-cards-scroll">
                  <div
                    v-for="(card, idx) in deckForm.questions"
                    :key="idx"
                    class="draft-card-item"
                  >
                    <div class="draft-card-head">
                      <div class="draft-card-badge">
                        <span class="card-num">#{{ idx + 1 }}</span>
                        <span class="card-type">{{ cardTypeLabel(card.question_type) }}</span>
                      </div>
                      <button
                        type="button"
                        class="card-remove-btn"
                        @click="removeCard(idx)"
                        title="Удалить свиток"
                      >
                        ✕
                      </button>
                    </div>

                    <div class="draft-card-body">
                      <div class="form-group">
                        <label class="field-label-sm">Текст вопроса / Задание</label>
                        <input
                          v-model="card.prompt"
                          type="text"
                          required
                          placeholder="What is your favorite spell?"
                          class="guild-input guild-input-sm"
                        />
                      </div>

                      <div class="form-row">
                        <div class="form-group flex-1">
                          <label class="field-label-sm">Варианты (через запятую)</label>
                          <input
                            v-model="card.optionsStr"
                            type="text"
                            required
                            placeholder="apple, banana, orange"
                            class="guild-input guild-input-sm"
                          />
                        </div>
                        <div class="form-group flex-1">
                          <label class="field-label-sm">Верный ответ</label>
                          <input
                            v-model="card.correct_answer"
                            type="text"
                            required
                            placeholder="apple"
                            class="guild-input guild-input-sm"
                          />
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Save button -->
              <div class="deck-form-footer">
                <button
                  type="submit"
                  class="save-deck-btn"
                  :disabled="saving || !deckForm.questions.length"
                >
                  <span v-if="saving">Вплавление в кодовую базу...</span>
                  <span v-else>Выковать колоду на сервер ➔</span>
                </button>
                <span v-if="feedbackMsg" class="feedback-text">{{ feedbackMsg }}</span>
              </div>
            </form>
          </div>

          <!-- ═══ RIGHT: ASSIGN DECK & STUDENT ROSTER (ГИЛЬДИЯ) ═══ -->
          <div class="workbench-panel roster-panel">
            <div class="panel-header">
              <span class="panel-icon">👥</span>
              <div>
                <h3 class="panel-title">УЧЕНИКИ ГИЛЬДИИ</h3>
                <p class="panel-sub">Назначение уроков и мониторинг прогресса странников</p>
              </div>
            </div>

            <!-- Level Selector for Class Assignment -->
            <div class="class-level-selector">
              <label class="field-label">Выберите ранг гильдии:</label>
              <div class="level-pills-row">
                <button
                  v-for="lvl in ['A1', 'A2', 'B1', 'B2', 'C1']"
                  :key="lvl"
                  type="button"
                  class="level-pill-btn"
                  :class="{ 'is-active': selectedClassLevel === lvl }"
                  @click="selectedClassLevel = lvl"
                >
                  {{ lvl }}
                </button>
              </div>
            </div>

            <!-- Simulated student roster -->
            <div class="student-roster-box">
              <div class="roster-head">
                <span class="roster-title">Список учеников ранга {{ selectedClassLevel }}:</span>
                <span class="roster-count">{{ filteredStudents.length }} путников</span>
              </div>

              <div class="students-list">
                <div
                  v-for="student in filteredStudents"
                  :key="student.id"
                  class="student-card"
                >
                  <div class="student-avatar-frame">
                    <span>{{ student.avatar }}</span>
                  </div>
                  <div class="student-meta">
                    <div class="student-name">{{ student.name }}</div>
                    <div class="student-sub">
                      <span>{{ student.completedLessons }} уроков пройдено</span>
                      <span class="student-xp">⭐ {{ student.xp }} XP</span>
                    </div>
                  </div>
                  <div class="student-badge" :class="student.status">
                    {{ student.statusLabel }}
                  </div>
                </div>
              </div>
            </div>

            <!-- Assignment Action Bar -->
            <div class="assignment-action-card">
              <div class="assign-info">
                <span class="assign-icon">📜</span>
                <div>
                  <div class="assign-title">Назначить квест рангу {{ selectedClassLevel }}</div>
                  <div class="assign-desc">Все ученики группы {{ selectedClassLevel }} получат уведомление на доске таверны</div>
                </div>
              </div>
              <button
                type="button"
                class="btn-assign-now"
                @click="assignDeckToGroup"
              >
                Отправить указ
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  isTeacher: { type: Boolean, default: false },
  token: { type: String, default: '' }
})

const emit = defineEmits(['close', 'deck-created'])

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// ── Deck Form State ──────────────────────────────────────────
const deckForm = ref({
  title: 'Заклинания Present Continuous',
  level: 'A1',
  questions: [
    {
      question_type: 'choice',
      prompt: 'He ___ a mystical book right now.',
      optionsStr: 'is reading, reads, was reading',
      correct_answer: 'is reading'
    },
    {
      question_type: 'builder',
      prompt: 'Соберите фразу: Они изучают заклинания',
      optionsStr: 'They, are, studying, spells',
      correct_answer: 'They are studying spells'
    }
  ]
})

const saving = ref(false)
const feedbackMsg = ref('')

function cardTypeLabel(type) {
  switch (type) {
    case 'choice': return 'Выбор'
    case 'builder': return 'Сборка'
    case 'match': return 'Связка'
    default: return 'Карта'
  }
}

function addCard(type) {
  if (type === 'choice') {
    deckForm.value.questions.push({
      question_type: 'choice',
      prompt: 'Выберите правильный перевод слова:',
      optionsStr: 'knight, wizard, archer',
      correct_answer: 'wizard'
    })
  } else if (type === 'builder') {
    deckForm.value.questions.push({
      question_type: 'builder',
      prompt: 'Соберите фразу из карточек:',
      optionsStr: 'I, am, ready, for, battle',
      correct_answer: 'I am ready for battle'
    })
  } else if (type === 'match') {
    deckForm.value.questions.push({
      question_type: 'match',
      prompt: 'Сопоставьте английские и русские руны:',
      optionsStr: 'fire:огонь, water:вода, earth:земля',
      correct_answer: 'fire:огонь, water:вода, earth:земля'
    })
  }
}

function removeCard(idx) {
  deckForm.value.questions.splice(idx, 1)
}

async function saveDeck() {
  if (!deckForm.value.questions.length) return
  saving.value = true
  feedbackMsg.value = ''

  const formattedQuestions = deckForm.value.questions.map(q => {
    let opts = q.optionsStr
    if (q.question_type === 'choice' || q.question_type === 'builder') {
      opts = q.optionsStr.split(',').map(s => s.trim()).filter(Boolean)
    }
    return {
      question_type: q.question_type,
      prompt: q.prompt.trim(),
      options: opts,
      correct_answer: q.correct_answer.trim()
    }
  })

  const payload = {
    title: deckForm.value.title.trim(),
    level: deckForm.value.level,
    questions: formattedQuestions
  }

  try {
    const headers = { 'Content-Type': 'application/json' }
    const token = props.token || localStorage.getItem('token')
    if (token) headers['Authorization'] = `Bearer ${token}`

    const res = await fetch(`${API_BASE}/api/teacher/lessons`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload)
    })

    const data = await res.json()
    if (res.ok) {
      feedbackMsg.value = '✨ Колода успешно выкована и добавлена на стол!'
      emit('deck-created', data)
      setTimeout(() => { feedbackMsg.value = '' }, 4000)
    } else {
      feedbackMsg.value = `Ошибка: ${data.detail || 'Не удалось сохранить'}`
    }
  } catch (err) {
    feedbackMsg.value = 'Сервер таверны недоступен (проверьте права Учителя)'
  } finally {
    saving.value = false
  }
}

// ── Students & Class Roster ──────────────────────────────────
const selectedClassLevel = ref('A1')

const mockStudents = [
  { id: 1, name: 'Михаил Юхнович', level: 'A1', avatar: '🧙‍♂️', completedLessons: 8, xp: 450, status: 'active', statusLabel: 'В игре' },
  { id: 2, name: 'Анна Воробей', level: 'A1', avatar: '🧝‍♀️', completedLessons: 6, xp: 320, status: 'active', statusLabel: 'В игре' },
  { id: 3, name: 'Артем Кравченко', level: 'A1', avatar: '🛡️', completedLessons: 4, xp: 210, status: 'idle', statusLabel: 'Отдыхает' },
  { id: 4, name: 'Дмитрий Алхимик', level: 'A2', avatar: '🧪', completedLessons: 12, xp: 820, status: 'active', statusLabel: 'В игре' },
  { id: 5, name: 'Елена Сокол', level: 'A2', avatar: '🏹', completedLessons: 10, xp: 680, status: 'idle', statusLabel: 'Отдыхает' },
  { id: 6, name: 'Иван Громов', level: 'B1', avatar: '⚔️', completedLessons: 22, xp: 1450, status: 'active', statusLabel: 'В игре' },
  { id: 7, name: 'Ольга Метель', level: 'B2', avatar: '🔮', completedLessons: 34, xp: 2300, status: 'active', statusLabel: 'В игре' },
  { id: 8, name: 'Константин Архивариус', level: 'C1', avatar: '👑', completedLessons: 48, xp: 3900, status: 'active', statusLabel: 'В игре' }
]

const filteredStudents = computed(() => {
  return mockStudents.filter(s => s.level === selectedClassLevel.value)
})

function assignDeckToGroup() {
  alert(`📜 Указ отправлен! Квест успешно назначен всем ученикам ранга ${selectedClassLevel.value}.`)
}
</script>

<style scoped>
.studio-fade-enter-active, .studio-fade-leave-active { transition: opacity 0.3s ease; }
.studio-fade-enter-from, .studio-fade-leave-to { opacity: 0; }

.guild-table-window {
  width: min(1180px, 98vw);
  max-height: 92vh;
  background:
    radial-gradient(ellipse at top, #241308 0%, #110803 70%),
    #0c0602;
  border: 3px solid #78350f;
  outline: 1.5px solid rgba(245, 158, 11, 0.4);
  border-radius: 14px;
  box-shadow:
    0 25px 60px rgba(0, 0, 0, 0.95),
    inset 0 0 35px rgba(0, 0, 0, 0.9),
    0 0 35px rgba(245, 158, 11, 0.2);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
}

/* Header */
.guild-header {
  padding: 18px 24px;
  background: linear-gradient(180deg, #2b160a 0%, #160a03 100%);
  border-bottom: 2px solid #5a290c;
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: relative;
}
.header-rivet {
  position: absolute;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #fde68a 0%, #b45309 60%, #451a03 100%);
  box-shadow: 0 1px 3px rgba(0,0,0,0.8);
}
.hr-l { top: 8px; left: 10px; }
.hr-r { top: 8px; right: 10px; }

.guild-title-box { display: flex; align-items: center; gap: 14px; }
.guild-sigil {
  font-size: 32px;
  filter: drop-shadow(0 0 10px rgba(245, 158, 11, 0.6));
}
.guild-title {
  font-family: 'Cinzel', serif;
  font-size: 19px;
  font-weight: 900;
  color: #fef3c7;
  letter-spacing: 0.06em;
  margin: 0;
  text-shadow: 0 2px 6px rgba(0, 0, 0, 0.9);
}
.guild-sub { font-size: 12px; color: #c4ab89; margin-top: 2px; }

.guild-header-actions { display: flex; align-items: center; gap: 12px; }
.role-badge {
  display: flex; align-items: center; gap: 6px;
  padding: 6px 14px; border-radius: 999px;
  background: rgba(120, 53, 15, 0.3);
  border: 1.5px solid #f59e0b;
  font-size: 12px; font-weight: 800; color: #fde68a;
  box-shadow: 0 0 10px rgba(245, 158, 11, 0.25);
}
.guild-close-btn {
  width: 32px; height: 32px;
  background: rgba(30, 14, 6, 0.7);
  border: 1px solid #78350f; border-radius: 6px;
  color: #fde68a; font-size: 16px; cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  transition: all 0.2s;
}
.guild-close-btn:hover { color: #fff; border-color: #ef4444; background: #78350f; }

/* Workbench 2 Columns */
.workbench-grid {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  flex: 1;
  overflow: hidden;
}

.workbench-panel {
  display: flex;
  flex-direction: column;
  padding: 20px 24px;
  overflow-y: auto;
  gap: 16px;
}
.deck-builder-panel {
  border-right: 2px solid #4a2107;
  background: rgba(16, 8, 3, 0.4);
}
.roster-panel {
  background: rgba(12, 6, 2, 0.6);
}

.panel-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 12px;
  border-bottom: 1.5px solid #4a2107;
}
.panel-icon { font-size: 24px; }
.panel-title {
  font-family: 'Cinzel', serif;
  font-size: 15px; font-weight: 800;
  letter-spacing: 0.06em;
  color: #fde68a;
  margin: 0;
}
.panel-sub { font-size: 11.5px; color: #a89178; margin-top: 2px; }

/* Forms */
.deck-form { display: flex; flex-direction: column; gap: 14px; flex: 1; }
.form-row { display: flex; gap: 12px; }
.form-group { display: flex; flex-direction: column; gap: 5px; }
.field-label { font-size: 12px; font-weight: 700; color: #e2cbb0; }
.field-label-sm { font-size: 11px; font-weight: 700; color: #a89178; }

.guild-input {
  background: #0f0703;
  border: 1.5px solid #5a290c;
  border-radius: 6px;
  padding: 9px 12px;
  color: #fef3c7;
  font-size: 13.5px;
  font-family: inherit;
  transition: all 0.2s;
}
.guild-input:focus {
  outline: none;
  border-color: #f59e0b;
  box-shadow: 0 0 10px rgba(245, 158, 11, 0.35);
}
.guild-select { cursor: pointer; }
.guild-input-sm { padding: 6px 10px; font-size: 12.5px; }

/* Cards container */
.cards-deck-container {
  background: #0a0402;
  border: 1.5px solid #4a2107;
  border-radius: 8px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}
.cards-deck-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.deck-count-tag {
  font-size: 12px; color: #d1b894;
}
.deck-count-tag strong { color: #f59e0b; }

.add-card-buttons { display: flex; gap: 6px; }
.btn-card-add {
  background: #1c0e06;
  border: 1px solid #78350f;
  color: #fde68a;
  padding: 5px 10px;
  border-radius: 6px;
  font-size: 11.5px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s;
}
.btn-card-add:hover {
  background: #78350f;
  border-color: #f59e0b;
  color: #fff;
  transform: translateY(-1px);
}

.deck-cards-scroll {
  max-height: 310px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-right: 4px;
}
.draft-card-item {
  background: rgba(30, 16, 8, 0.85);
  border: 1.5px solid #5a290c;
  border-radius: 8px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.draft-card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.draft-card-badge { display: flex; align-items: center; gap: 6px; }
.card-num { font-weight: 900; color: #f59e0b; font-size: 12px; }
.card-type {
  font-size: 10.5px; font-weight: 800;
  background: rgba(120, 53, 15, 0.4);
  border: 1px solid #78350f;
  color: #fde68a; padding: 1px 6px; border-radius: 4px;
}
.card-remove-btn {
  background: none; border: none; color: #8c6a49;
  cursor: pointer; font-size: 14px;
}
.card-remove-btn:hover { color: #ef4444; }

.draft-card-body { display: flex; flex-direction: column; gap: 8px; }

/* Deck footer */
.deck-form-footer {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 4px;
}
.save-deck-btn {
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 60%, #78350f 100%);
  border: 1.5px solid #fde68a;
  border-radius: 8px;
  color: #1a0b02;
  font-family: 'Cinzel', serif;
  font-weight: 900;
  font-size: 13px;
  padding: 10px 20px;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(245, 158, 11, 0.4);
  transition: all 0.2s;
}
.save-deck-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(245, 158, 11, 0.6);
  filter: brightness(1.08);
}
.save-deck-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.feedback-text { font-size: 12.5px; font-weight: 700; color: #6ee7b7; }

/* Level Pills */
.class-level-selector { display: flex; flex-direction: column; gap: 8px; }
.level-pills-row { display: flex; gap: 8px; }
.level-pill-btn {
  flex: 1;
  background: #150a04;
  border: 1.5px solid #5a290c;
  border-radius: 6px;
  color: #d1b894;
  font-weight: 800;
  font-size: 13px;
  padding: 7px;
  cursor: pointer;
  transition: all 0.2s;
}
.level-pill-btn:hover {
  border-color: #f59e0b;
  color: #fef3c7;
}
.level-pill-btn.is-active {
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 100%);
  color: #1a0b02;
  border-color: #fde68a;
  box-shadow: 0 0 12px rgba(245, 158, 11, 0.4);
}

/* Student roster */
.student-roster-box {
  background: #0a0402;
  border: 1.5px solid #4a2107;
  border-radius: 8px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}
.roster-head {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #d1b894;
}
.roster-count { color: #f59e0b; font-weight: 700; }

.students-list {
  max-height: 250px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.student-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  background: rgba(30, 16, 8, 0.7);
  border: 1px solid #4a2107;
  border-radius: 6px;
}
.student-avatar-frame {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #1c0e06;
  border: 1px solid #78350f;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
}
.student-meta { flex: 1; }
.student-name { font-size: 12.5px; font-weight: 800; color: #fef3c7; }
.student-sub { font-size: 11px; color: #a89178; display: flex; gap: 8px; }
.student-xp { color: #fbbf24; font-weight: 700; }

.student-badge {
  font-size: 10.5px;
  font-weight: 800;
  padding: 2px 8px;
  border-radius: 999px;
}
.student-badge.active {
  background: rgba(16, 185, 129, 0.15);
  border: 1px solid #10b981;
  color: #6ee7b7;
}
.student-badge.idle {
  background: rgba(156, 163, 175, 0.1);
  border: 1px solid #4b5563;
  color: #9ca3af;
}

/* Assignment Action */
.assignment-action-card {
  background: linear-gradient(135deg, rgba(120, 53, 15, 0.25), rgba(40, 20, 8, 0.6));
  border: 1.5px solid #78350f;
  border-radius: 8px;
  padding: 12px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.assign-info { display: flex; align-items: center; gap: 10px; }
.assign-icon { font-size: 24px; }
.assign-title { font-family: 'Cinzel', serif; font-size: 13px; font-weight: 800; color: #fde68a; }
.assign-desc { font-size: 11px; color: #a89178; margin-top: 1px; }

.btn-assign-now {
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 100%);
  color: #1a0b02;
  border: 1.5px solid #fde68a;
  border-radius: 6px;
  font-weight: 800;
  font-size: 12px;
  padding: 8px 16px;
  cursor: pointer;
  white-space: nowrap;
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.35);
  transition: all 0.2s;
}
.btn-assign-now:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(245, 158, 11, 0.55);
}

@media (max-width: 860px) {
  .workbench-grid { grid-template-columns: 1fr; }
  .deck-builder-panel { border-right: none; border-bottom: 2px solid #4a2107; }
}
</style>
