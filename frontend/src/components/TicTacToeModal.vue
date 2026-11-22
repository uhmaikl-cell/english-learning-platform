<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-window tictactoe-window">
      <!-- Ornate Dark Fantasy Header with Brass Rivets -->
      <div class="modal-header">
        <div class="plaque-rivet rivet-tl"></div>
        <div class="plaque-rivet rivet-tr"></div>
        <div class="modal-title-box">
          <div class="modal-sigil-icon">⚔️</div>
          <div>
            <h3 class="modal-title">ИСПЫТАНИЕ СЕРДЦА</h3>
            <p class="modal-sub">Сразитесь с крупье: Клинки (⚔️) против Щитов (🛡️)</p>
          </div>
        </div>
        <button class="modal-close-btn" @click="$emit('close')" title="Закрыть">✕</button>
      </div>

      <div class="tictactoe-body">
        <!-- Status Banner -->
        <div class="ttt-status-banner" :class="'status-' + gameStatus">
          <div v-if="gameStatus === 'playing'" class="status-content">
            <span class="status-icon">⚔️</span>
            <span>Ваш ход: выберите свободную руну на алтаре</span>
          </div>
          <div v-else-if="gameStatus === 'player_win'" class="status-content victory">
            <span class="status-icon">🎉</span>
            <span>ПОБЕДА! Клинки сокрушили оборону (+1 ❤️ восстановлено!)</span>
          </div>
          <div v-else-if="gameStatus === 'bot_win'" class="status-content defeat">
            <span class="status-icon">💀</span>
            <span>ПОРАЖЕНИЕ! Щиты оппонента выстояли. Попробуйте снова!</span>
          </div>
          <div v-else-if="gameStatus === 'draw'" class="status-content draw">
            <span class="status-icon">🤝</span>
            <span>НИЧЬЯ! Клинки и щиты равны. Сыграйте снова!</span>
          </div>
        </div>

        <!-- 3x3 Stone Altar Grid -->
        <div class="ttt-board-frame">
          <div class="ttt-board">
            <button
              v-for="(cell, idx) in board"
              :key="idx"
              :class="[
                'ttt-cell',
                {
                  'cell-swords': cell === 'X',
                  'cell-shields': cell === 'O',
                  'cell-empty': cell === ''
                }
              ]"
              :disabled="cell !== '' || gameStatus !== 'playing'"
              @click="$emit('player-move', idx)"
            >
              <Transition name="symbol-pop">
                <span v-if="cell === 'X'" class="rune-symbol swords-symbol">⚔️</span>
                <span v-else-if="cell === 'O'" class="rune-symbol shields-symbol">🛡️</span>
              </Transition>
            </button>
          </div>
        </div>

        <!-- Action Controls -->
        <div class="ttt-controls">
          <button class="btn btn-secondary-fantasy" @click="$emit('reset')">
            <span class="btn-icon">🔄</span>
            <span>Новый раунд</span>
          </button>
        </div>

        <div class="divider-line">
          <span class="divider-sigil">⚜</span>
          <span class="divider-text">ИЛИ ВЫКУП ЖИЗНИ</span>
          <span class="divider-sigil">⚜</span>
        </div>

        <!-- Life purchase with XP -->
        <div class="xp-purchase-box">
          <div class="purchase-info">
            <span class="purchase-title">Восстановить сердце за 50 XP</span>
            <p class="purchase-sub">Баланс: <strong class="xp-val">{{ xp }} XP</strong> (Жизней: {{ lives }}/5)</p>
          </div>
          <button
            class="btn btn-gold-fantasy"
            :disabled="xp < 50 || lives >= 5"
            @click="$emit('purchase-life')"
          >
            <span class="btn-icon">❤️</span>
            <span>Купить (+1)</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  board: { type: Array, default: () => Array(9).fill('') },
  gameStatus: { type: String, default: 'playing' },
  xp: { type: Number, default: 0 },
  lives: { type: Number, default: 5 }
})
defineEmits(['close', 'player-move', 'reset', 'purchase-life'])
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(4, 2, 1, 0.78);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 350;
  backdrop-filter: blur(8px);
  padding: 16px;
}

.modal-window {
  background:
    radial-gradient(ellipse at 50% 15%, rgba(245, 158, 11, 0.08) 0%, rgba(25, 13, 7, 0.95) 75%),
    #140b06;
  border: 3px solid #633211;
  outline: 1.5px solid rgba(245, 158, 11, 0.4);
  border-radius: 12px;
  box-shadow:
    0 16px 45px rgba(0, 0, 0, 0.9),
    inset 0 0 25px rgba(0, 0, 0, 0.8),
    0 0 30px rgba(245, 158, 11, 0.15);
  max-height: 92vh;
  overflow-y: auto;
  width: 100%;
  max-width: 460px;
  animation: modal-enter 0.28s cubic-bezier(0.34, 1.56, 0.64, 1);
  position: relative;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 24px;
  background: linear-gradient(180deg, #2b1509 0%, #190c05 100%);
  border-bottom: 2px solid #5a2c0f;
  position: relative;
}

.plaque-rivet {
  position: absolute;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: radial-gradient(circle at 30% 30%, #fde68a 0%, #92400e 60%, #451a03 100%);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
}
.rivet-tl { top: 8px; left: 10px; }
.rivet-tr { top: 8px; right: 10px; }

.modal-title-box {
  display: flex;
  align-items: center;
  gap: 12px;
}
.modal-sigil-icon {
  font-size: 28px;
  filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.8));
}
.modal-title {
  font-family: 'Cinzel', serif, system-ui;
  font-size: 17px;
  font-weight: 800;
  letter-spacing: 0.08em;
  color: #fef3c7;
  text-shadow: 0 2px 6px rgba(0, 0, 0, 0.9);
  margin: 0;
}
.modal-sub {
  font-size: 12px;
  color: #d1b894;
  margin: 2px 0 0;
}

.modal-close-btn {
  background: rgba(43, 21, 9, 0.7);
  border: 1px solid #78350f;
  color: #fcd34d;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  width: 32px;
  height: 32px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.18s ease;
}
.modal-close-btn:hover {
  background: #78350f;
  color: #fff;
  border-color: #f59e0b;
  transform: scale(1.08);
}

.tictactoe-body {
  padding: 20px 24px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

/* Status Banner */
.ttt-status-banner {
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 13.5px;
  font-weight: 700;
  text-align: center;
  background: rgba(30, 16, 8, 0.85);
  border: 1px solid #78350f;
  color: #fde68a;
}
.ttt-status-banner.status-player_win {
  background: rgba(16, 185, 129, 0.16);
  border-color: #10b981;
  color: #6ee7b7;
  box-shadow: 0 0 16px rgba(16, 185, 129, 0.35);
}
.ttt-status-banner.status-bot_win {
  background: rgba(239, 68, 68, 0.16);
  border-color: #ef4444;
  color: #fca5a5;
  box-shadow: 0 0 16px rgba(239, 68, 68, 0.35);
}
.ttt-status-banner.status-draw {
  background: rgba(245, 158, 11, 0.16);
  border-color: #f59e0b;
  color: #fde68a;
}
.status-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

/* Board Frame */
.ttt-board-frame {
  background: #110904;
  border: 2px solid #5a2a0d;
  border-radius: 10px;
  padding: 12px;
  box-shadow: inset 0 0 18px rgba(0, 0, 0, 0.9);
}
.ttt-board {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}
.ttt-cell {
  aspect-ratio: 1;
  background: radial-gradient(circle at 50% 30%, #2b180d 0%, #150b06 100%);
  border: 2px solid #5a3014;
  outline: 1px solid rgba(245, 158, 11, 0.25);
  border-radius: 8px;
  box-shadow: inset 0 3px 6px rgba(0, 0, 0, 0.8), 0 4px 10px rgba(0, 0, 0, 0.6);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  padding: 0;
}
.ttt-cell:hover:not(:disabled) {
  border-color: #f59e0b;
  outline-color: #fde68a;
  box-shadow: inset 0 0 15px rgba(245, 158, 11, 0.35), 0 0 16px rgba(245, 158, 11, 0.45);
  transform: scale(1.05);
}
.ttt-cell:disabled {
  cursor: default;
}

.ttt-cell.cell-swords {
  border-color: #d97706;
  outline-color: #f59e0b;
  background: radial-gradient(circle, rgba(217, 119, 6, 0.25) 0%, #1c0d05 100%);
  box-shadow: inset 0 0 20px rgba(245, 158, 11, 0.45), 0 0 12px rgba(245, 158, 11, 0.3);
}
.ttt-cell.cell-shields {
  border-color: #0284c7;
  outline-color: #38bdf8;
  background: radial-gradient(circle, rgba(2, 132, 199, 0.25) 0%, #06111e 100%);
  box-shadow: inset 0 0 20px rgba(56, 189, 248, 0.45), 0 0 12px rgba(56, 189, 248, 0.3);
}

.rune-symbol {
  font-size: 38px;
  filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.9));
  user-select: none;
}
.swords-symbol {
  filter: drop-shadow(0 0 12px rgba(245, 158, 11, 0.85));
}
.shields-symbol {
  filter: drop-shadow(0 0 12px rgba(56, 189, 248, 0.85));
}

/* Animations */
.symbol-pop-enter-active {
  animation: pop-in 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes pop-in {
  0% { transform: scale(0.2) rotate(-20deg); opacity: 0; }
  100% { transform: scale(1) rotate(0deg); opacity: 1; }
}

.ttt-controls {
  display: flex;
  justify-content: center;
}

.btn-secondary-fantasy {
  background: linear-gradient(180deg, #2b180d 0%, #170c06 100%);
  color: #fde68a;
  border: 1.5px solid #78350f;
  outline: 1px solid rgba(245, 158, 11, 0.3);
  padding: 10px 22px;
  border-radius: 6px;
  font-weight: 700;
  font-size: 13.5px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.6);
}
.btn-secondary-fantasy:hover {
  border-color: #f59e0b;
  color: #fff;
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(245, 158, 11, 0.3);
}

.divider-line {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: #8c6a49;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
}
.divider-line::before,
.divider-line::after {
  content: '';
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent 0%, #5a2c0f 50%, transparent 100%);
}

/* XP Purchase Box */
.xp-purchase-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  background: rgba(30, 16, 8, 0.8);
  border: 1.5px solid #5a2a0d;
  border-radius: 8px;
  padding: 14px 18px;
}
.purchase-title {
  font-weight: 700;
  font-size: 13.5px;
  color: #fde68a;
}
.purchase-sub {
  font-size: 12px;
  color: #a89073;
  margin: 2px 0 0;
}
.xp-val {
  color: #fbbf24;
}

.btn-gold-fantasy {
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 100%);
  color: #1a0b02;
  border: 1.5px solid #fde68a;
  padding: 10px 18px;
  border-radius: 6px;
  font-weight: 800;
  font-size: 13px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.4);
  transition: all 0.2s;
  white-space: nowrap;
}
.btn-gold-fantasy:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(245, 158, 11, 0.6);
  filter: brightness(1.1);
}
.btn-gold-fantasy:disabled {
  opacity: 0.45;
  cursor: not-allowed;
  filter: grayscale(0.8);
}

@keyframes modal-enter {
  from {
    transform: translateY(24px) scale(0.96);
    opacity: 0;
  }
  to {
    transform: translateY(0) scale(1);
    opacity: 1;
  }
}
</style>
