<template>
  <div class="opponent-container">
    <!-- Hanging Lamp above table -->
    <div class="lamp-fixture">
      <div class="lamp-wire"></div>
      <div class="lamp-shade"></div>
      <div class="lamp-light-cone"></div>
    </div>

    <!-- The Opponent Silhouette in the Shadows -->
    <div class="opponent-silhouette-wrap">
      <!-- Speech bubble whispers -->
      <div class="opponent-whisper" :class="{ 'whisper-active': true }">
        <span class="whisper-quote">«</span>
        <span class="whisper-text">{{ currentDialogue }}</span>
        <span class="whisper-quote">»</span>
      </div>

      <!-- Stylized Hooded Magus Cat / Goblin Dealer (Inscryption / Buckshot style, but friendly-spooky) -->
      <div class="opponent-body animate-breathe">
        <svg class="opponent-svg" viewBox="0 0 240 200" fill="none" xmlns="http://www.w3.org/2000/svg">
          <!-- Dark Cloak Silhouette -->
          <path d="M40 190 C30 140 50 70 80 50 C100 45 140 45 160 50 C190 70 210 140 200 190 Z" fill="#0c0914" stroke="#241a33" stroke-width="2"/>
          
          <!-- Hood interior darkness -->
          <path d="M75 75 C70 120 75 145 120 145 C165 145 170 120 165 75 C155 55 85 55 75 75 Z" fill="#050308"/>
          
          <!-- Cute/spooky Cat Ears or Horns poking through hood -->
          <polygon points="65,65 50,30 85,50" fill="#0c0914" stroke="#3b2b52" stroke-width="1.5"/>
          <polygon points="175,65 190,30 155,50" fill="#0c0914" stroke="#3b2b52" stroke-width="1.5"/>
          <polygon points="62,60 55,38 78,50" fill="#2d133b"/>
          <polygon points="178,60 185,38 162,50" fill="#2d133b"/>

          <!-- Glowing Eyes (The signature Inscryption / Buckshot look!) -->
          <ellipse cx="102" cy="98" rx="10" ry="12" fill="#fbbf24" class="eye-glow"/>
          <ellipse cx="138" cy="98" rx="10" ry="12" fill="#fbbf24" class="eye-glow"/>
          <!-- Slit Pupils with subtle blink animation -->
          <ellipse cx="102" cy="98" rx="3.5" ry="9" fill="#1e1300" class="pupil-eye"/>
          <ellipse cx="138" cy="98" rx="3.5" ry="9" fill="#1e1300" class="pupil-eye"/>
          <circle cx="99" cy="94" r="2.5" fill="#ffffff"/>
          <circle cx="135" cy="94" r="2.5" fill="#ffffff"/>

          <!-- Mysterious Pendant / Runestone around neck -->
          <polygon points="120,150 128,165 120,180 112,165" fill="#8b5cf6" stroke="#c084fc" stroke-width="1.5" class="pendant-glow"/>
        </svg>

        <!-- Opponent's Paws/Hands resting on the far table edge -->
        <div class="table-hands">
          <div class="hand-left">🐾</div>
          <div class="dealer-deck-stack" title="Колода соперника">🎴</div>
          <div class="hand-right">🐾</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const dialogues = [
  'Твой ход, путник. Выбери карту со стола...',
  'Знания — сильнейшее заклинание в этой таверне.',
  'Каждая карта приближает тебя к Владыке Ранга.',
  'Ошибешься — потеряешь сердечко. Будь внимателен...',
  'Хе-хе... Сыграй карту, пока горит эта лампа.'
]

const currentDialogue = ref(dialogues[0])
let dialogTimer = null

onMounted(() => {
  let idx = 0
  dialogTimer = setInterval(() => {
    idx = (idx + 1) % dialogues.length
    currentDialogue.value = dialogues[idx]
  }, 7000)
})

onUnmounted(() => {
  clearInterval(dialogTimer)
})
</script>

<style scoped>
.opponent-container {
  width: 100%;
  height: 220px;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  pointer-events: none;
  z-index: 10;
}

/* ═══ HANGING LAMP ═══ */
.lamp-fixture {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  z-index: 25;
}

.lamp-wire {
  width: 2px;
  height: 38px;
  background: #332d42;
  box-shadow: 0 0 4px rgba(0, 0, 0, 0.8);
}

.lamp-shade {
  width: 70px;
  height: 22px;
  background: linear-gradient(180deg, #1c1926 0%, #0d0a14 100%);
  border: 1.5px solid #4a3b66;
  border-bottom: 2px solid #fbbf24;
  border-radius: 12px 12px 4px 4px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.8), 0 0 15px rgba(251, 191, 36, 0.35);
}

/* Light cone shining downward onto the table */
.lamp-light-cone {
  position: absolute;
  top: 50px;
  left: 50%;
  transform: translateX(-50%);
  width: 780px;
  height: 600px;
  background: radial-gradient(ellipse at 50% 0%, rgba(254, 240, 138, 0.16) 0%, rgba(217, 119, 6, 0.08) 35%, rgba(10, 6, 18, 0) 70%);
  pointer-events: none;
  z-index: 2;
}

/* ═══ OPPONENT SILHOUETTE ═══ */
.opponent-silhouette-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  z-index: 15;
  margin-bottom: -10px;
  pointer-events: auto;
}

/* Atmospheric whisper line */
.opponent-whisper {
  background: rgba(13, 9, 21, 0.85);
  border: 1px solid #48346b;
  border-radius: 999px;
  padding: 5px 18px;
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
  backdrop-filter: blur(8px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.7), 0 0 12px rgba(139, 92, 246, 0.2);
  transition: all 0.3s;
}

.whisper-quote {
  color: #fbbf24;
  font-size: 16px;
  font-weight: 900;
}

.whisper-text {
  font-size: 13px;
  font-weight: 700;
  color: #e2e8f0;
  letter-spacing: 0.3px;
  font-style: italic;
}

.opponent-body {
  width: 220px;
  height: 140px;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
}

.opponent-svg {
  width: 100%;
  height: 100%;
  filter: drop-shadow(0 8px 16px rgba(0, 0, 0, 0.9));
}

/* Glowing Eyes */
.eye-glow {
  filter: drop-shadow(0 0 10px #fbbf24);
  animation: eye-pulse 3s infinite alternate ease-in-out;
}

@keyframes eye-pulse {
  0%, 100% { fill: #f59e0b; filter: drop-shadow(0 0 8px #f59e0b); }
  50% { fill: #fef08a; filter: drop-shadow(0 0 16px #fde047); }
}

.pendant-glow {
  filter: drop-shadow(0 0 8px #8b5cf6);
  animation: pendant-pulse 2s infinite alternate;
}
@keyframes pendant-pulse {
  from { opacity: 0.7; }
  to { opacity: 1; filter: drop-shadow(0 0 14px #a855f7); }
}

/* Breathing animation */
.animate-breathe {
  animation: opponent-breathe 4s infinite ease-in-out;
  transform-origin: bottom center;
}

@keyframes opponent-breathe {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-4px) scale(1.02); }
}

/* Hands on table */
.table-hands {
  position: absolute;
  bottom: 0px;
  width: 190px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 18px;
  filter: drop-shadow(0 2px 6px rgba(0,0,0,0.8));
  opacity: 0.85;
}

.dealer-deck-stack {
  font-size: 24px;
  filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.9));
  transform: rotate(-8deg);
}
</style>
