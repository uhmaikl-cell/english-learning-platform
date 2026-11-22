<template>
  <!-- ═══ DARK FANTASY ACHIEVEMENT VAULT (ГАЛЕРЕЯ АРТЕФАКТОВ) ═══ -->
  <Transition name="vault-fade">
    <div
      class="fixed inset-0 z-[400] flex items-center justify-center p-4"
      style="background: rgba(3, 1, 1, 0.86); backdrop-filter: blur(8px);"
      @click.self="$emit('close')"
    >
      <div class="vault-window">
        <!-- Corner Rivets -->
        <div class="vault-rivet vr-tl"></div>
        <div class="vault-rivet vr-tr"></div>
        <div class="vault-rivet vr-bl"></div>
        <div class="vault-rivet vr-br"></div>

        <!-- Header: gold rune title & progress -->
        <div class="vault-header">
          <div class="vault-header-top">
            <div class="vault-title-row">
              <span class="vault-sigil">🏆</span>
              <div>
                <h2 class="vault-title">СОКРОВИЩНИЦА АРТЕФАКТОВ</h2>
                <p class="vault-sub">{{ unlockedCount }} из {{ achievements.length }} реликвий разблокировано</p>
              </div>
            </div>

            <button class="vault-close" @click="$emit('close')" title="Закрыть">✕</button>
          </div>

          <!-- Vault XP / Relics Progress Bar -->
          <div class="vault-progress-section">
            <div class="progress-labels">
              <span>Прогресс реликвий</span>
              <span class="pct-val">{{ Math.round((unlockedCount / Math.max(1, achievements.length)) * 100) }}%</span>
            </div>
            <div class="vault-xp-bar-wrap">
              <div
                class="vault-xp-bar"
                :style="`width: ${Math.min(100, (unlockedCount / Math.max(1, achievements.length)) * 100)}%`"
              ></div>
            </div>
          </div>
        </div>

        <!-- Achievement Cards Grid -->
        <div class="vault-grid">
          <div
            v-for="ach in achievements"
            :key="ach.id"
            class="medal-wrap"
            :class="{ 'is-unlocked': ach.is_unlocked, 'is-locked': !ach.is_unlocked }"
          >
            <!-- 3D Card (Front / Back on hover) -->
            <div class="medal-card">
              <!-- Front Face -->
              <div class="medal-face medal-front">
                <div class="medal-icon-ring">
                  <span class="medal-emoji">{{ ach.is_unlocked ? (ach.icon || '🏆') : '🔒' }}</span>
                </div>
                <h4 class="medal-name">{{ ach.title }}</h4>
                <span class="medal-badge" :class="ach.is_unlocked ? 'badge-gold' : 'badge-locked'">
                  {{ ach.is_unlocked ? '✦ Получено' : 'Заблокировано' }}
                </span>

                <!-- Showcase Equipped indicator -->
                <div v-if="ach.is_unlocked && isEquipped(ach)" class="showcase-indicator">
                  <span>В витрине профиля ✨</span>
                </div>
              </div>

              <!-- Back Face with description and equip button -->
              <div class="medal-face medal-back">
                <div class="medal-icon-ring back-ring">
                  <span class="medal-emoji">{{ ach.is_unlocked ? '✨' : '🗝️' }}</span>
                </div>
                <p class="medal-desc">{{ ach.description }}</p>
                <span v-if="ach.is_unlocked && ach.unlocked_at" class="medal-date">
                  Получено: {{ formatDate(ach.unlocked_at) }}
                </span>

                <!-- Equip to Profile Action -->
                <div class="medal-actions">
                  <button
                    v-if="ach.is_unlocked"
                    type="button"
                    class="btn-equip-relic"
                    :class="{ 'is-active': isEquipped(ach) }"
                    @click.stop="toggleEquip(ach)"
                  >
                    {{ isEquipped(ach) ? 'Убрать из витрины' : 'Выставить в профиль' }}
                  </button>
                  <button
                    v-else
                    type="button"
                    class="btn-equip-relic is-disabled"
                    disabled
                    title="Артефакт заперт! Выполните задание для разблокировки"
                  >
                    🔒 Недоступно
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- Empty state -->
          <div v-if="!achievements.length" class="vault-empty">
            <span class="empty-icon">🛡️</span>
            <p>Реликвии гильдии пока не найдены.<br>Проходите квесты в таверне и побеждайте боссов!</p>
          </div>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  achievements: { type: Array, default: () => [] }
})
const emit = defineEmits(['close', 'equip-achievement'])

const unlockedCount = computed(() => props.achievements.filter(a => a.is_unlocked).length)

// Equipped achievement state (stored in localStorage)
const equippedAchId = ref(
  (() => {
    try {
      const saved = localStorage.getItem('engtruck_showcased_achievement')
      return saved ? JSON.parse(saved)?.id : null
    } catch {
      return null
    }
  })()
)

function isEquipped(ach) {
  return equippedAchId.value === ach.id
}

function toggleEquip(ach) {
  if (!ach.is_unlocked) return
  if (isEquipped(ach)) {
    localStorage.removeItem('engtruck_showcased_achievement')
    equippedAchId.value = null
    emit('equip-achievement', null)
  } else {
    localStorage.setItem('engtruck_showcased_achievement', JSON.stringify(ach))
    equippedAchId.value = ach.id
    emit('equip-achievement', ach)
  }
}

function formatDate(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short', year: 'numeric' })
}
</script>

<style scoped>
.vault-fade-enter-active, .vault-fade-leave-active { transition: opacity 0.3s ease; }
.vault-fade-enter-from, .vault-fade-leave-to { opacity: 0; }

.vault-window {
  position: relative;
  width: min(920px, 96vw);
  max-height: 90vh;
  overflow-y: auto;
  background:
    radial-gradient(ellipse at top, #261308 0%, #110703 70%),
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
}

/* Corner Rivets */
.vault-rivet {
  position: absolute;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #fde68a 0%, #b45309 60%, #451a03 100%);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
  z-index: 20;
}
.vr-tl { top: 8px; left: 10px; }
.vr-tr { top: 8px; right: 10px; }
.vr-bl { bottom: 8px; left: 10px; }
.vr-br { bottom: 8px; right: 10px; }

/* Header */
.vault-header {
  position: sticky;
  top: 0;
  z-index: 15;
  padding: 20px 26px 16px;
  background: linear-gradient(180deg, #2b1509 85%, transparent);
  border-bottom: 2px solid #5a290c;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.vault-header-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.vault-title-row {
  display: flex;
  align-items: center;
  gap: 14px;
}
.vault-sigil {
  font-size: 32px;
  filter: drop-shadow(0 2px 8px rgba(245, 158, 11, 0.6));
}
.vault-title {
  font-family: 'Cinzel', serif;
  font-size: 19px;
  font-weight: 900;
  letter-spacing: 0.06em;
  color: #fef3c7;
  text-shadow: 0 2px 6px rgba(0, 0, 0, 0.9);
  margin: 0;
}
.vault-sub {
  font-size: 12px;
  color: #d1b894;
  margin: 2px 0 0;
}

.vault-close {
  background: rgba(30, 14, 6, 0.7);
  border: 1px solid #78350f;
  color: #fde68a;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  width: 32px;
  height: 32px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}
.vault-close:hover {
  background: #78350f;
  color: #fff;
  border-color: #ef4444;
}

/* Progress bar */
.vault-progress-section {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.progress-labels {
  display: flex;
  justify-content: space-between;
  font-size: 11.5px;
  font-weight: 700;
  color: #a89178;
}
.pct-val {
  color: #f59e0b;
}
.vault-xp-bar-wrap {
  width: 100%;
  height: 6px;
  background: #100602;
  border: 1px solid #4a2107;
  border-radius: 999px;
  overflow: hidden;
}
.vault-xp-bar {
  height: 100%;
  background: linear-gradient(90deg, #f59e0b, #fbbf24);
  border-radius: 999px;
  transition: width 0.6s ease;
  box-shadow: 0 0 10px rgba(245, 158, 11, 0.6);
}

/* Grid */
.vault-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
  gap: 18px;
  padding: 22px 26px 30px;
}

/* 3D Medal Wrap */
.medal-wrap {
  perspective: 900px;
  height: 225px;
}
.medal-card {
  width: 100%;
  height: 100%;
  position: relative;
  transform-style: preserve-3d;
  transition: transform 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
  cursor: pointer;
}
.medal-wrap:hover .medal-card {
  transform: rotateY(180deg);
}

/* Shared Face */
.medal-face {
  position: absolute;
  inset: 0;
  backface-visibility: hidden;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 14px 12px;
  text-align: center;
  transition: all 0.25s;
}

/* Front Face */
.medal-front {
  background: linear-gradient(160deg, #241308 0%, #120703 100%);
  border: 1.5px solid #5a290c;
  box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.8), 0 4px 12px rgba(0, 0, 0, 0.6);
}
.is-unlocked .medal-front {
  border-color: #f59e0b;
  box-shadow:
    0 0 16px rgba(245, 158, 11, 0.25),
    inset 0 1px 1px rgba(254, 240, 138, 0.25);
  background: linear-gradient(160deg, #2e180b 0%, #160a04 100%);
}
.is-locked .medal-front {
  filter: grayscale(1) opacity(0.5);
  border-color: #381a07;
  cursor: not-allowed;
}

/* Back Face */
.medal-back {
  transform: rotateY(180deg);
  background: linear-gradient(160deg, #200f06 0%, #0e0502 100%);
  border: 1.5px solid #78350f;
  justify-content: space-between;
}
.is-unlocked .medal-back {
  border-color: #f59e0b;
  box-shadow: 0 0 18px rgba(245, 158, 11, 0.3);
}
.is-locked .medal-back {
  filter: grayscale(1) opacity(0.5);
  border-color: #381a07;
  cursor: not-allowed;
}

/* Icon Ring */
.medal-icon-ring {
  width: 58px;
  height: 58px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: radial-gradient(circle, rgba(120, 53, 15, 0.4) 0%, transparent 70%);
  border: 1.5px solid #5a290c;
}
.is-unlocked .medal-front .medal-icon-ring {
  border-color: #f59e0b;
  background: radial-gradient(circle, rgba(245, 158, 11, 0.25) 0%, transparent 70%);
  box-shadow: 0 0 14px rgba(245, 158, 11, 0.35);
}
.back-ring {
  border-color: #78350f;
}
.medal-emoji { font-size: 28px; }

/* Text */
.medal-name {
  font-family: 'Cinzel', serif;
  font-size: 12.5px;
  font-weight: 800;
  color: #fef3c7;
  line-height: 1.3;
  margin: 0;
}
.medal-badge {
  font-size: 10px;
  font-weight: 800;
  padding: 2px 8px;
  border-radius: 999px;
}
.badge-gold {
  background: rgba(245, 158, 11, 0.18);
  color: #fbbf24;
  border: 1px solid rgba(245, 158, 11, 0.4);
}
.badge-locked {
  background: rgba(80, 40, 20, 0.3);
  color: #8c6a49;
  border: 1px solid #4a2107;
}

.showcase-indicator {
  font-size: 9.5px;
  font-weight: 800;
  color: #6ee7b7;
  background: rgba(16, 185, 129, 0.15);
  border: 1px solid #10b981;
  padding: 1px 6px;
  border-radius: 4px;
}

.medal-desc {
  font-size: 11px;
  color: #d1b894;
  line-height: 1.4;
  margin: 0;
}
.medal-date {
  font-size: 10px;
  color: #f59e0b;
}

/* Equip Button */
.medal-actions {
  width: 100%;
}
.btn-equip-relic {
  width: 100%;
  padding: 6px 10px;
  border-radius: 6px;
  font-weight: 800;
  font-size: 11px;
  cursor: pointer;
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 100%);
  border: 1px solid #fde68a;
  color: #1a0b02;
  box-shadow: 0 2px 8px rgba(245, 158, 11, 0.4);
  transition: all 0.2s;
}
.btn-equip-relic:hover:not(:disabled) {
  transform: translateY(-1px);
  filter: brightness(1.1);
}
.btn-equip-relic.is-active {
  background: #1c0e06;
  border-color: #10b981;
  color: #6ee7b7;
  box-shadow: 0 0 10px rgba(16, 185, 129, 0.3);
}
.btn-equip-relic.is-disabled {
  background: #140904;
  border-color: #381a07;
  color: #6b5038;
  cursor: not-allowed;
  box-shadow: none;
}

.vault-empty {
  grid-column: 1 / -1;
  text-align: center;
  color: #8c6a49;
  padding: 50px 16px;
  line-height: 1.6;
}
.empty-icon {
  font-size: 38px;
  display: block;
  margin-bottom: 8px;
}
</style>
