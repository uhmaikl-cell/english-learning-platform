<template>
  <!-- ═══ GRIMOIRE - ANCIENT MAGICAL DICTIONARY ═══ -->
  <Transition name="grimoire-fade">
    <div
      class="fixed inset-0 z-[400] flex items-center justify-center p-4"
      style="background: rgba(4, 2, 1, 0.82); backdrop-filter: blur(8px);"
      @click.self="$emit('close')"
    >
      <div class="grimoire-book">
        <!-- Corner metal filigree brackets -->
        <div class="book-fleuron fl-tl">⚜</div>
        <div class="book-fleuron fl-tr">⚜</div>
        <div class="book-fleuron fl-bl">⚜</div>
        <div class="book-fleuron fl-br">⚜</div>

        <!-- Heavy leather embossed book spine -->
        <div class="book-spine"></div>
        <div class="book-clasp">
          <span class="clasp-gem">💎</span>
        </div>

        <!-- ═══ LEFT PAGE: Word list + search ═══ -->
        <div class="book-page page-left">
          <div class="page-header">
            <div class="header-seal">📖</div>
            <div>
              <h2 class="grimoire-title">ГРИМУАР ЗАКЛИНАНИЙ</h2>
              <p class="grimoire-sub">{{ filteredWords.length }} слов вписано в фолиант</p>
            </div>
          </div>

          <!-- Search Rune Input -->
          <div class="grimoire-search">
            <span class="search-rune">🔍</span>
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Поиск по рунам и словам..."
              class="grimoire-input"
            />
          </div>

          <!-- Word Scroll List -->
          <div class="word-scroll">
            <div
              v-for="word in filteredWords"
              :key="word.id"
              class="word-entry"
              :class="{ 'selected': selectedWord?.id === word.id }"
              @click="selectedWord = word"
            >
              <div class="word-entry-main">
                <span class="word-en">{{ word.word }}</span>
                <span class="word-sep">✦</span>
                <span class="word-ru">{{ word.translation }}</span>
              </div>
              <div class="word-entry-actions">
                <button
                  class="entry-btn speak-btn"
                  @click.stop="$emit('speak', word.word)"
                  title="Озвучить заклинание"
                >🔊</button>
                <button
                  class="entry-btn del-btn"
                  @click.stop="$emit('delete-word', word.id)"
                  title="Стереть руну"
                >✕</button>
              </div>
            </div>

            <div v-if="filteredWords.length === 0" class="grimoire-empty">
              <span class="empty-rune">📜</span>
              <p class="empty-title">Страницы пусты...</p>
              <p class="empty-hint">Впишите первое тайное слово на правой странице!</p>
            </div>
          </div>
        </div>

        <!-- ═══ RIGHT PAGE: Add word form + detail ═══ -->
        <div class="book-page page-right">
          <!-- Word detail view if selected -->
          <div v-if="selectedWord" class="word-detail">
            <div class="detail-icon">✨</div>
            <h3 class="detail-en">{{ selectedWord.word }}</h3>
            <p class="detail-ru">{{ selectedWord.translation }}</p>
            <p v-if="selectedWord.context_sentence" class="detail-ctx">
              «{{ selectedWord.context_sentence }}»
            </p>
            <div class="detail-actions">
              <button class="detail-speak-btn" @click="$emit('speak', selectedWord.word)">
                🔊 Озвучить заклятие
              </button>
              <button class="detail-close-btn" @click="selectedWord = null">
                К форме записи ➔
              </button>
            </div>
          </div>

          <!-- Add word form -->
          <template v-else>
            <div class="page-header">
              <div class="header-seal">✒️</div>
              <div>
                <h2 class="grimoire-title">ВПИСАТЬ В СВИТОК</h2>
                <p class="grimoire-sub">Новое слово навеки сохранится в вашем гримуаре</p>
              </div>
            </div>

            <form class="grimoire-form" @submit.prevent="handleAddWord">
              <div class="form-field">
                <label class="field-label">Слово на английском</label>
                <input
                  v-model="newWord.word"
                  type="text"
                  placeholder="persistent"
                  required
                  class="grimoire-input"
                />
              </div>

              <div class="form-field">
                <label class="field-label">Перевод (Русский язык)</label>
                <input
                  v-model="newWord.translation"
                  type="text"
                  placeholder="упорный, стойкий"
                  required
                  class="grimoire-input"
                />
              </div>

              <div class="form-field">
                <label class="field-label">Контекст / Фраза (Опционально)</label>
                <input
                  v-model="newWord.context"
                  type="text"
                  placeholder="The brave warrior was persistent in battle."
                  class="grimoire-input"
                />
              </div>

              <button type="submit" class="grimoire-add-btn" :disabled="adding">
                <span class="btn-sigil">⚜</span>
                <span v-if="adding">Вплетение магии...</span>
                <span v-else>Вписать в Гримуар</span>
                <span class="btn-sigil">⚜</span>
              </button>
            </form>

            <!-- Decorative Runes along page footer -->
            <div class="rune-decoration" aria-hidden="true">
              <span v-for="r in ['ᚠ','ᚢ','ᚦ','ᚨ','ᚱ','ᚲ']" :key="r" class="rune">{{ r }}</span>
            </div>
          </template>

          <!-- Book close button at the bottom -->
          <button class="grimoire-close" @click="$emit('close')">
            Закрыть фолиант ✕
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  words:  { type: Array,   default: () => [] },
  adding: { type: Boolean, default: false }
})
const emit = defineEmits(['close', 'add-word', 'delete-word', 'speak'])

const newWord      = ref({ word: '', translation: '', context: '' })
const searchQuery  = ref('')
const selectedWord = ref(null)

const filteredWords = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  if (!q) return props.words
  return props.words.filter(w =>
    w.word.toLowerCase().includes(q) || w.translation.toLowerCase().includes(q)
  )
})

function handleAddWord() {
  emit('add-word', { ...newWord.value })
  newWord.value = { word: '', translation: '', context: '' }
}
</script>

<style scoped>
.grimoire-fade-enter-active, .grimoire-fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.grimoire-fade-enter-from, .grimoire-fade-leave-to {
  opacity: 0;
  transform: scale(0.95) translateY(12px);
}

.grimoire-book {
  display: flex;
  width: min(920px, 96vw);
  max-height: 88vh;
  position: relative;
  border-radius: 14px;
  background: #190e06;
  border: 4px solid #633211;
  outline: 2px solid rgba(245, 158, 11, 0.45);
  box-shadow:
    0 25px 65px rgba(0, 0, 0, 0.95),
    inset 0 0 45px rgba(0, 0, 0, 0.9),
    0 0 35px rgba(245, 158, 11, 0.2);
  overflow: hidden;
}

/* Metal Corner Fleurons */
.book-fleuron {
  position: absolute;
  font-size: 14px;
  color: #f59e0b;
  text-shadow: 0 0 6px rgba(245, 158, 11, 0.6);
  z-index: 20;
  pointer-events: none;
}
.fl-tl { top: 6px; left: 8px; }
.fl-tr { top: 6px; right: 8px; }
.fl-bl { bottom: 6px; left: 8px; }
.fl-br { bottom: 6px; right: 8px; }

/* Book Spine */
.book-spine {
  position: absolute;
  left: 50%;
  top: 0;
  bottom: 0;
  width: 14px;
  transform: translateX(-50%);
  background: linear-gradient(90deg, #100602 0%, #3f1e09 50%, #100602 100%);
  border-left: 1px solid #5a2c0f;
  border-right: 1px solid #5a2c0f;
  z-index: 15;
  box-shadow: 0 0 16px rgba(0, 0, 0, 0.95);
}

.book-clasp {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 32px;
  height: 32px;
  transform: translate(-50%, -50%);
  background: radial-gradient(circle, #fde68a 0%, #d97706 60%, #451a03 100%);
  border: 2px solid #fef3c7;
  border-radius: 50%;
  z-index: 18;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 0 16px rgba(245, 158, 11, 0.8);
}
.clasp-gem {
  font-size: 14px;
}

/* Book Pages */
.book-page {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 24px 28px;
  background:
    radial-gradient(ellipse at 50% 20%, rgba(245, 158, 11, 0.05) 0%, rgba(20, 10, 5, 0.98) 85%),
    #130a04;
  overflow-y: auto;
  position: relative;
}
.page-left {
  border-right: 1px solid #4a2107;
  padding-right: 24px;
}
.page-right {
  border-left: 1px solid #4a2107;
  padding-left: 24px;
}

/* Page Header */
.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 12px;
  border-bottom: 1.5px solid #4a2107;
}
.header-seal {
  font-size: 26px;
  filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.8));
}
.grimoire-title {
  font-family: 'Cinzel', serif;
  font-size: 16px;
  font-weight: 800;
  letter-spacing: 0.08em;
  color: #fef3c7;
  text-shadow: 0 2px 6px rgba(0, 0, 0, 0.9);
  margin: 0;
}
.grimoire-sub {
  font-size: 11.5px;
  color: #d1b894;
  margin: 2px 0 0;
}

/* Search */
.grimoire-search {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #0f0703;
  border: 1.5px solid #5a2c0f;
  border-radius: 8px;
  padding: 8px 12px;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.8);
}
.search-rune {
  font-size: 15px;
}
.grimoire-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: #fef3c7;
  font-size: 13.5px;
  font-family: inherit;
}
.grimoire-input::placeholder {
  color: #8c6a49;
}

/* Word Scroll */
.word-scroll {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-height: 240px;
  max-height: 480px;
  padding-right: 4px;
}
.word-entry {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  background: rgba(30, 16, 8, 0.7);
  border: 1px solid #4a2107;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.18s ease;
}
.word-entry:hover {
  background: rgba(120, 53, 15, 0.25);
  border-color: #f59e0b;
  transform: translateX(3px);
}
.word-entry.selected {
  background: rgba(245, 158, 11, 0.18);
  border-color: #f59e0b;
  box-shadow: 0 0 12px rgba(245, 158, 11, 0.3);
}

.word-entry-main {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13.5px;
}
.word-en {
  font-weight: 800;
  color: #fde68a;
}
.word-sep {
  font-size: 10px;
  color: #78350f;
}
.word-ru {
  color: #d1b894;
}

.word-entry-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}
.entry-btn {
  background: none;
  border: none;
  font-size: 15px;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: all 0.15s;
}
.entry-btn:hover {
  transform: scale(1.15);
}
.speak-btn {
  color: #f59e0b;
}
.del-btn {
  color: #8c6a49;
}
.del-btn:hover {
  color: #ef4444;
}

.grimoire-empty {
  text-align: center;
  padding: 40px 16px;
  color: #8c6a49;
}
.empty-rune {
  font-size: 32px;
  display: block;
  margin-bottom: 8px;
}
.empty-title {
  font-family: 'Cinzel', serif;
  font-weight: 700;
  color: #d1b894;
}
.empty-hint {
  font-size: 12px;
  margin-top: 4px;
}

/* Detail view */
.word-detail {
  padding: 20px 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 12px;
  background: rgba(30, 16, 8, 0.6);
  border: 1px solid #5a2c0f;
  border-radius: 10px;
}
.detail-icon {
  font-size: 32px;
}
.detail-en {
  font-family: 'Cinzel', serif;
  font-size: 22px;
  font-weight: 800;
  color: #fde68a;
  margin: 0;
}
.detail-ru {
  font-size: 16px;
  color: #fef3c7;
  margin: 0;
}
.detail-ctx {
  font-size: 13px;
  font-style: italic;
  color: #c4ab89;
  background: rgba(12, 6, 2, 0.6);
  padding: 10px 14px;
  border-radius: 6px;
  border-left: 3px solid #f59e0b;
}
.detail-actions {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}
.detail-speak-btn {
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 100%);
  color: #1a0b02;
  border: 1.5px solid #fde68a;
  padding: 9px 18px;
  border-radius: 6px;
  font-weight: 800;
  font-size: 13px;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.35);
  transition: all 0.2s;
}
.detail-speak-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(245, 158, 11, 0.55);
}
.detail-close-btn {
  background: #1c0e06;
  border: 1px solid #5a2c0f;
  color: #d1b894;
  padding: 9px 16px;
  border-radius: 6px;
  font-size: 12.5px;
  cursor: pointer;
  transition: all 0.2s;
}
.detail-close-btn:hover {
  border-color: #f59e0b;
  color: #fef3c7;
}

/* Form */
.grimoire-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.form-field {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.field-label {
  font-size: 12px;
  font-weight: 700;
  color: #d1b894;
}
.grimoire-form .grimoire-input {
  background: #0f0703;
  border: 1.5px solid #5a2c0f;
  border-radius: 6px;
  padding: 9px 12px;
}
.grimoire-form .grimoire-input:focus {
  border-color: #f59e0b;
  box-shadow: 0 0 10px rgba(245, 158, 11, 0.35);
}

.grimoire-add-btn {
  margin-top: 6px;
  padding: 12px 18px;
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 60%, #78350f 100%);
  border: 1.5px solid #fde68a;
  border-radius: 8px;
  color: #1a0b02;
  font-family: 'Cinzel', serif;
  font-weight: 900;
  font-size: 13.5px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  box-shadow: 0 4px 15px rgba(245, 158, 11, 0.4);
  transition: all 0.2s;
}
.grimoire-add-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(245, 158, 11, 0.6);
  filter: brightness(1.08);
}
.grimoire-add-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.rune-decoration {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 14px;
  color: #5a2c0f;
  font-size: 18px;
  user-select: none;
}

.grimoire-close {
  margin-top: auto;
  align-self: flex-end;
  background: none;
  border: 1px solid #5a2c0f;
  color: #a89178;
  padding: 6px 14px;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}
.grimoire-close:hover {
  border-color: #f59e0b;
  color: #fef3c7;
}

@media (max-width: 768px) {
  .grimoire-book {
    flex-direction: column;
    max-height: 94vh;
  }
  .book-spine, .book-clasp {
    display: none;
  }
}
</style>
