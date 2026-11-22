<template>
  <!-- Full-Screen Video Game HUD (Corners Positioning) -->
  <div class="game-hud-layer pointer-events-none">
    <!-- ═══ TOP-LEFT HUD: HERO HEALTH & IDENTITY ═══ -->
    <div class="hud-corner-top-left pointer-events-auto">
      <div class="hero-status-plate" @click="$emit('open-profile')" title="Открыть профиль героя">
        <!-- Hero Avatar with customizable frame -->
        <div class="hero-avatar-gem" :class="`frame-${heroFrame}`">
          <img v-if="customAvatar" :src="customAvatar" class="avatar-hud-img" alt="Avatar" />
          <span v-else>{{ heroAvatar }}</span>
          <div class="avatar-lvl-mini">ур. {{ playerLevel }}</div>
        </div>

        <div class="hero-info-box">
          <div class="hero-name-row">
            <span class="hero-name">{{ displayName }}</span>
            <span class="hero-badge" :class="{ 'badge-teacher': isTeacher }">
              {{ isTeacher ? 'АРХИМАГ' : 'СТУДЕНТ' }}
            </span>
          </div>

          <!-- 5 Ruby Hearts (Health Bar) -->
          <div class="hero-hearts-row" :class="{ 'shake-anim': heartShaking }">
            <span
              v-for="i in 5"
              :key="i"
              :class="['ruby-heart', { 'heart-empty': i > lives }]"
              :title="`Жизнь ${i}/5`"
            >❤️</span>
          </div>
        </div>

        <!-- Streak Fire Badge with glowing flame animation -->
        <div class="streak-pod" title="Серия дней активности (Огонь знаний)">
          <span class="streak-flame">🔥</span>
          <span class="streak-num">{{ streakDays }}</span>
        </div>
      </div>
    </div>

    <!-- ═══ TOP-RIGHT HUD: XP & GAME TOOLS ═══ -->
    <div class="hud-corner-top-right pointer-events-auto">
      <div class="hero-actions-plate">
        <!-- XP Mana Crystal with level progress -->
        <div class="xp-crystal-pod" @click="$emit('open-profile')" title="Очки опыта (XP) и уровень">
          <span class="xp-gem">⭐</span>
          <div class="xp-text-block">
            <span class="xp-count">{{ xp }} XP</span>
            <div class="xp-mini-bar">
              <div class="xp-mini-fill" :style="`width: ${(xp % 200) / 2}%`"></div>
            </div>
          </div>
        </div>

        <!-- Game Tools Buttons -->
        <div class="hud-btn-group">
          <!-- Teacher Studio button (Architect / Alchemist Deck Builder) -->
          <button
            v-if="isTeacher"
            class="hud-action-btn hud-btn-studio"
            title="Мастерская Архимага (Конструктор колод)"
            @click="$emit('open-studio')"
          >
            <span class="btn-icon">🔮</span>
            <span class="btn-label">Мастерская</span>
          </button>

          <!-- Relics (Achievements Vault) -->
          <button class="hud-action-btn" title="Артефакты и Награды (Ачивки)" @click="$emit('open-achievements')">
            <span class="btn-icon">🏆</span>
            <span class="btn-label">Артефакты</span>
          </button>

          <!-- Tavern (Tic-Tac-Toe life refill) -->
          <button class="hud-action-btn hud-btn-tavern" title="Таверна: Крестики-нолики за жизни" @click="$emit('open-tictactoe')">
            <span class="btn-icon">🎲</span>
            <span class="btn-label">Таверна</span>
          </button>

          <!-- Profile / Auth -->
          <button class="hud-action-btn hud-btn-auth" title="Профиль и Авторизация" @click="$emit('open-auth')">
            <span class="btn-icon">👤</span>
            <span class="btn-label">{{ currentUser ? 'Кабинет' : 'Вход' }}</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  lives: { type: Number, default: 5 },
  xp: { type: Number, default: 250 },
  streakDays: { type: Number, default: 5 },
  heartShaking: { type: Boolean, default: false },
  currentUser: { type: Object, default: null },
  dictionaryCount: { type: Number, default: 0 }
})

defineEmits(['open-dictionary', 'open-achievements', 'open-tictactoe', 'open-auth', 'open-profile', 'open-studio'])

const customAvatar = ref(localStorage.getItem('engtruck_custom_avatar') || null)
const heroAvatar = computed(() => localStorage.getItem('engtruck_avatar') || '🧙‍♂️')
const heroFrame = computed(() => localStorage.getItem('engtruck_frame') || 'gold')
const playerLevel = computed(() => Math.floor(props.xp / 200) + 1)

function refreshAvatar() {
  customAvatar.value = localStorage.getItem('engtruck_custom_avatar') || null
}

onMounted(() => {
  window.addEventListener('engtruck-avatar-updated', refreshAvatar)
  window.addEventListener('storage', refreshAvatar)
})

onUnmounted(() => {
  window.removeEventListener('engtruck-avatar-updated', refreshAvatar)
  window.removeEventListener('storage', refreshAvatar)
})

const isTeacher = computed(() => props.currentUser?.role === 'teacher')

const displayName = computed(() => {
  if (props.currentUser?.username) return props.currentUser.username
  if (props.currentUser?.email) return props.currentUser.email.split('@')[0]
  return 'Благородный Путник'
})
</script>

<style scoped>
.game-hud-layer {
  position: fixed;
  inset: 0;
  z-index: 50;
  padding: 16px 20px;
}

/* ═══ TOP-LEFT ═══ */
.hud-corner-top-left {
  position: absolute;
  top: 14px;
  left: 18px;
}

.hero-status-plate {
  display: flex;
  align-items: center;
  gap: 12px;
  background: #1c120c;
  border: 1px solid #8b5a2b;
  border-radius: 18px;
  padding: 8px 16px 8px 10px;
  backdrop-filter: blur(12px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.85), inset 0 1px 1px rgba(212, 175, 55, 0.2);
  cursor: pointer;
  transition: all 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.hero-status-plate:hover {
  transform: translateY(-2px);
  border-color: #d4af37;
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.9), 0 0 20px rgba(212, 175, 55, 0.4);
}

.hero-avatar-gem {
  position: relative;
  width: 44px;
  height: 44px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  transition: all 0.2s;
  overflow: hidden;
}
.avatar-hud-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 12px;
}
.avatar-lvl-mini {
  position: absolute;
  bottom: -4px;
  background: linear-gradient(180deg, #d4af37 0%, #8b5a2b 100%);
  color: #1a0b02;
  font-size: 8px;
  font-weight: 900;
  padding: 0 4px;
  border-radius: 999px;
  border: 1px solid #fef08a;
  box-shadow: 0 2px 4px rgba(0,0,0,0.7);
}

/* Avatar Frames */
.frame-wood {
  background: radial-gradient(circle, #78350f, #451a03);
  border: 2px solid #b45309;
}
.frame-iron {
  background: radial-gradient(circle, #475569, #1e293b);
  border: 2px solid #94a3b8;
}
.frame-gold {
  background: radial-gradient(circle, #78350f 0%, #1c120c 100%);
  border: 2px solid #d4af37;
  box-shadow: 0 0 12px rgba(212, 175, 55, 0.4);
}
.frame-arcane {
  background: radial-gradient(circle, #92400e 0%, #2e1005 100%);
  border: 2px solid #f59e0b;
  box-shadow: 0 0 14px rgba(245, 158, 11, 0.45);
}

.hero-info-box {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.hero-name-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.hero-name {
  font-size: 14px;
  font-weight: 800;
  color: #fef3c7;
  letter-spacing: 0.5px;
}

.hero-badge {
  font-size: 9px;
  font-weight: 900;
  background: #3a2312;
  border: 1px solid #8b5a2b;
  color: #f3d299;
  padding: 1px 7px;
  border-radius: 999px;
  letter-spacing: 0.5px;
}
.badge-teacher {
  background: #4a280e;
  border-color: #d4af37;
  color: #fde68a;
  box-shadow: 0 0 10px rgba(212, 175, 55, 0.3);
}

.hero-hearts-row {
  display: flex;
  gap: 4px;
}

.ruby-heart {
  font-size: 17px;
  filter: drop-shadow(0 0 6px rgba(239, 68, 68, 0.8));
  transition: transform 0.2s, filter 0.2s;
}

.ruby-heart.heart-empty {
  filter: grayscale(1) opacity(0.25);
}

.streak-pod {
  display: flex;
  align-items: center;
  gap: 4px;
  background: #2a180e;
  border: 1px solid #8b5a2b;
  padding: 4px 10px;
  border-radius: 999px;
  margin-left: 4px;
  box-shadow: 0 0 10px rgba(212, 175, 55, 0.15);
}

.streak-flame {
  font-size: 16px;
  animation: flame-pulse 1.8s ease-in-out infinite alternate;
}

@keyframes flame-pulse {
  from { transform: scale(1); filter: drop-shadow(0 0 4px #f59e0b); }
  to { transform: scale(1.2) translateY(-1px); filter: drop-shadow(0 0 10px #ef4444); }
}

.streak-num { font-size: 13px; font-weight: 900; color: #fbbf24; }

/* ═══ TOP-RIGHT ═══ */
.hud-corner-top-right {
  position: absolute;
  top: 14px;
  right: 18px;
}

.hero-actions-plate {
  display: flex;
  align-items: center;
  gap: 12px;
}

.xp-crystal-pod {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #1c120c;
  border: 1px solid #8b5a2b;
  border-radius: 16px;
  padding: 6px 14px;
  backdrop-filter: blur(12px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.8), inset 0 1px 1px rgba(212, 175, 55, 0.2);
  cursor: pointer;
  transition: all 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.xp-crystal-pod:hover {
  transform: translateY(-2px);
  border-color: #d4af37;
  box-shadow: 0 10px 26px rgba(0, 0, 0, 0.85), 0 0 16px rgba(212, 175, 55, 0.35);
}

.xp-gem { font-size: 18px; }
.xp-text-block { display: flex; flex-direction: column; gap: 2px; }
.xp-count { font-size: 13px; font-weight: 900; color: #fde68a; }
.xp-mini-bar {
  width: 50px; height: 3px;
  background: rgba(0, 0, 0, 0.6);
  border-radius: 999px;
  overflow: hidden;
}
.xp-mini-fill {
  height: 100%;
  background: linear-gradient(90deg, #d97706, #f59e0b);
}

.hud-btn-group {
  display: flex;
  gap: 8px;
}

.hud-action-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  background: #1c120c;
  border: 1px solid #8b5a2b;
  border-radius: 14px;
  padding: 8px 14px;
  color: #fef3c7;
  font-size: 12px;
  font-weight: 800;
  cursor: pointer;
  backdrop-filter: blur(10px);
  transition: all 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.7), inset 0 1px 1px rgba(212, 175, 55, 0.15);
}

.hud-action-btn:hover {
  transform: translateY(-2px);
  border-color: #d4af37;
  color: #fff;
  background: #2a1a10;
  box-shadow: 0 8px 22px rgba(0, 0, 0, 0.85), 0 0 18px rgba(212, 175, 55, 0.4);
}

.hud-btn-studio {
  border-color: #8b5a2b;
  background: #1c120c;
  color: #fde68a;
}
.hud-btn-studio:hover {
  background: #2e1a0c;
  border-color: #d4af37;
  color: #fff;
  box-shadow: 0 0 18px rgba(212, 175, 55, 0.45);
}

.hud-btn-tavern {
  border-color: #8b5a2b;
  background: #1c120c;
  color: #fef3c7;
}
.hud-btn-tavern:hover {
  background: #2e1a0c;
  border-color: #d4af37;
  color: #fff;
  box-shadow: 0 0 18px rgba(212, 175, 55, 0.45);
}

.hud-btn-auth {
  border-color: #8b5a2b;
  background: #1c120c;
  color: #fef3c7;
}
.hud-btn-auth:hover {
  background: #2e1a0c;
  border-color: #d4af37;
  color: #fff;
  box-shadow: 0 0 18px rgba(212, 175, 55, 0.45);
}

.btn-icon { font-size: 15px; }
.btn-label { letter-spacing: 0.3px; }

.btn-pill {
  background: #8b5a2b;
  color: #fef3c7;
  font-size: 10px;
  font-weight: 900;
  padding: 1px 6px;
  border-radius: 999px;
  margin-left: 2px;
}

.shake-anim {
  animation: shake 0.5s cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
}

@keyframes shake {
  10%, 90% { transform: translate3d(-1px, 0, 0); }
  20%, 80% { transform: translate3d(2px, 0, 0); }
  30%, 50%, 70% { transform: translate3d(-3px, 0, 0); }
  40%, 60% { transform: translate3d(3px, 0, 0); }
}

@media (max-width: 900px) {
  .btn-label { display: none; }
  .hero-status-plate { padding: 6px 12px; }
}
</style>
