<template>
  <Transition name="profile-fade">
    <div
      class="fixed inset-0 z-[450] flex items-center justify-center p-3 sm:p-4"
      style="background: rgba(0, 0, 0, 0.88); backdrop-filter: blur(8px);"
      @click.self="$emit('close')"
    >
      <div class="fantasy-profile-window">
        <!-- Close button -->
        <button class="profile-close-btn" @click="$emit('close')" title="Закрыть">✕</button>

        <!-- Profile Header: Custom Avatar & Hero Titles -->
        <div class="profile-header">
          <div class="avatar-portrait-frame">
            <!-- Custom Image Avatar if uploaded -->
            <img
              v-if="customAvatar"
              :src="customAvatar"
              alt="Герб героя"
              class="avatar-custom-img"
            />
            <!-- Fallback Default Avatar Emoji -->
            <span v-else class="avatar-default-emoji">{{ defaultAvatar }}</span>

            <!-- Level Medal Badge -->
            <div class="avatar-level-badge">ур. {{ playerLevel }}</div>
          </div>

          <div class="profile-title-box">
            <h3 class="profile-hero-name">{{ userName }}</h3>
            <div class="profile-role-seal" :class="{ 'seal-teacher': isTeacher }">
              <span class="role-icon">{{ isTeacher ? '📜' : '🎓' }}</span>
              <span class="role-name">{{ isTeacher ? 'Архимаг-Наставник (Учитель)' : 'Искатель Знаний (Студент)' }}</span>
            </div>
            <!-- Upload Avatar Controls -->
            <div class="avatar-actions-row">
              <input
                ref="avatarInputRef"
                type="file"
                accept="image/*"
                class="hidden"
                @change="handleAvatarUpload"
              />
              <button
                type="button"
                class="btn-avatar-action btn-upload"
                @click="triggerAvatarSelect"
                title="Загрузить изображение своего персонажа или герба"
              >
                <span>📷</span>
                <span>{{ customAvatar ? 'Сменить аватар' : 'Загрузить аватар' }}</span>
              </button>
              <button
                v-if="customAvatar"
                type="button"
                class="btn-avatar-action btn-reset"
                @click="resetAvatar"
                title="Сбросить на стандартный герб"
              >
                <span>✕</span>
                <span>Сброс</span>
              </button>
            </div>
          </div>
        </div>

        <!-- Level & XP Progress Section -->
        <div class="profile-xp-section">
          <div class="xp-labels-row">
            <span class="xp-level-title">⚜ Уровень мастерства {{ playerLevel }}</span>
            <span class="xp-ratio-text">{{ currentLevelXp }} / {{ nextLevelXpRequired }} XP</span>
          </div>
          <div class="xp-progress-track">
            <div class="xp-progress-fill" :style="`width: ${levelProgressPercent}%`"></div>
          </div>
          <div class="xp-total-hint">Всего накоплено: {{ xp }} XP</div>
        </div>

        <!-- RPG Stats Tablets (Hearts, Streak Flame, Words, Relics) -->
        <div class="profile-stats-grid">
          <div class="stat-tablet">
            <span class="tablet-icon">❤️</span>
            <div class="tablet-val">{{ lives }} / 5</div>
            <div class="tablet-label">Энергия жизни</div>
          </div>

          <div class="stat-tablet">
            <span class="tablet-icon">🔥</span>
            <div class="tablet-val">{{ streakDays }} дн.</div>
            <div class="tablet-label">Серия пламени</div>
          </div>

          <div class="stat-tablet">
            <span class="tablet-icon">📖</span>
            <div class="tablet-val">{{ dictCount }}</div>
            <div class="tablet-label">Слов в гримуаре</div>
          </div>

          <div class="stat-tablet">
            <span class="tablet-icon">🏆</span>
            <div class="tablet-val">{{ relicsCount }}</div>
            <div class="tablet-label">Найдено реликвий</div>
          </div>
        </div>

        <!-- ═══ SHOWCASED RELIC / EQUIPPED ACHIEVEMENT PEDESTAL ═══ -->
        <div class="showcased-relic-section">
          <div class="section-wood-header">
            <span class="header-sigil">⚜</span>
            <h4 class="section-title">ВЫСТАВЛЕННАЯ РЕЛИКВИЯ В ЗАЛЕ СЛАВЫ</h4>
            <span class="header-sigil">⚜</span>
          </div>

          <!-- Active Equipped Achievement -->
          <div v-if="showcasedRelic" class="equipped-trophy-pedestal">
            <div class="trophy-gem-halo">
              <span class="trophy-emoji">{{ showcasedRelic.icon || '🏆' }}</span>
            </div>
            <div class="trophy-info">
              <div class="trophy-title-row">
                <span class="trophy-name">{{ showcasedRelic.name || showcasedRelic.title }}</span>
                <span class="trophy-rarity-pill">ОСВОЕНО</span>
              </div>
              <p class="trophy-desc">{{ showcasedRelic.description || 'Легендарное свершение искателя' }}</p>
            </div>
            <button
              type="button"
              class="btn-remove-relic"
              @click="unequipRelic"
              title="Убрать реликвию с пьедестала"
            >
              Снять
            </button>
          </div>

          <!-- Empty Pedestal Placeholder -->
          <div v-else class="empty-trophy-pedestal">
            <span class="empty-pedestal-icon">🛡️</span>
            <div class="empty-pedestal-content">
              <div class="empty-title">Пьедестал славы пуст</div>
              <p class="empty-desc">Откройте Зал Реликвий, выберите разблокированное достижение и нажмите «Выставить в профиль».</p>
            </div>
            <button
              type="button"
              class="btn-open-vault"
              @click="$emit('open-achievements'); $emit('close')"
            >
              В Зал Реликвий 🏆
            </button>
          </div>
        </div>

        <!-- Footer Actions: Teacher Studio (RBAC) & Logout -->
        <div class="profile-card-footer">
          <button
            v-if="isTeacher"
            type="button"
            class="btn-studio-shortcut"
            @click="$emit('open-studio'); $emit('close')"
          >
            <span class="shortcut-icon">🔮</span>
            <span>Войти в Мастерскую Архимага</span>
          </button>
          <button
            type="button"
            class="btn-logout"
            @click="$emit('logout'); $emit('close')"
          >
            <span>🚪</span>
            <span>{{ currentUser ? 'Сменить учетную запись' : 'Войти в гильдию' }}</span>
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const props = defineProps({
  currentUser: { type: Object, default: null },
  lives: { type: Number, default: 5 },
  xp: { type: Number, default: 0 },
  streakDays: { type: Number, default: 0 },
  dictCount: { type: Number, default: 0 },
  relicsCount: { type: Number, default: 0 }
})

const emit = defineEmits(['close', 'logout', 'open-studio', 'open-achievements'])

const avatarInputRef = ref(null)
const customAvatar = ref(localStorage.getItem('engtruck_custom_avatar') || null)
const defaultAvatar = ref(localStorage.getItem('engtruck_avatar') || '🧙‍♂️')

const showcasedRelic = ref(null)

function loadShowcasedRelic() {
  try {
    const raw = localStorage.getItem('engtruck_showcased_achievement')
    if (raw) {
      showcasedRelic.value = JSON.parse(raw)
    } else {
      showcasedRelic.value = null
    }
  } catch {
    showcasedRelic.value = null
  }
}

function unequipRelic() {
  localStorage.removeItem('engtruck_showcased_achievement')
  localStorage.removeItem('engtruck_showcased_achievement_id')
  showcasedRelic.value = null
  window.dispatchEvent(new Event('engtruck-achievement-equipped'))
}

function triggerAvatarSelect() {
  avatarInputRef.value?.click()
}

function handleAvatarUpload(event) {
  const file = event.target.files?.[0]
  if (!file) return
  if (file.size > 2.5 * 1024 * 1024) {
    alert('Изображение слишком велико (максимум 2.5 МБ). Выберите файл меньшего размера.')
    return
  }
  const reader = new FileReader()
  reader.onload = (e) => {
    const base64 = e.target.result
    customAvatar.value = base64
    localStorage.setItem('engtruck_custom_avatar', base64)
    window.dispatchEvent(new Event('engtruck-avatar-updated'))
  }
  reader.readAsDataURL(file)
}

function resetAvatar() {
  customAvatar.value = null
  localStorage.removeItem('engtruck_custom_avatar')
  window.dispatchEvent(new Event('engtruck-avatar-updated'))
}

const userName = computed(() => {
  if (props.currentUser?.username) return props.currentUser.username
  if (props.currentUser?.email) return props.currentUser.email.split('@')[0]
  return 'Благородный Искатель'
})

const isTeacher = computed(() => props.currentUser?.role === 'teacher')

// Level calculation: 200 XP per level
const playerLevel = computed(() => Math.floor(props.xp / 200) + 1)
const currentLevelXp = computed(() => props.xp % 200)
const nextLevelXpRequired = ref(200)
const levelProgressPercent = computed(() => Math.min(100, (currentLevelXp.value / 200) * 100))

onMounted(() => {
  loadShowcasedRelic()
})
</script>

<style scoped>
.profile-fade-enter-active, .profile-fade-leave-active {
  transition: opacity 0.25s ease, transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.profile-fade-enter-from, .profile-fade-leave-to {
  opacity: 0;
  transform: scale(0.96) translateY(8px);
}

/* ═══ DARK FANTASY TAVERN PROFILE WINDOW ═══ */
.fantasy-profile-window {
  position: relative;
  width: min(560px, 95vw);
  max-height: 92vh;
  overflow-y: auto;
  background:
    radial-gradient(ellipse at 50% 0%, rgba(245, 158, 11, 0.08) 0%, rgba(18, 11, 6, 0.98) 75%),
    linear-gradient(180deg, #1b0f06 0%, #0d0703 100%);
  border: 3px solid #854d0e;
  border-radius: 20px;
  box-shadow:
    0 0 0 1px #451a03,
    0 0 35px rgba(245, 158, 11, 0.25),
    0 30px 60px rgba(0, 0, 0, 0.95);
  padding: 24px 22px 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  color: #fef3c7;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.profile-close-btn {
  position: absolute;
  top: 14px;
  right: 16px;
  background: rgba(45, 26, 10, 0.85);
  border: 1.5px solid #854d0e;
  border-radius: 8px;
  color: #fbbf24;
  width: 32px;
  height: 32px;
  font-size: 15px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  z-index: 10;
}
.profile-close-btn:hover {
  color: #ef4444;
  border-color: #ef4444;
  background: rgba(239, 68, 68, 0.15);
  transform: scale(1.05);
}

/* ═══ HEADER: AVATAR & HERO INFO ═══ */
.profile-header {
  display: flex;
  align-items: center;
  gap: 18px;
  padding-bottom: 6px;
}

.avatar-portrait-frame {
  position: relative;
  width: 82px;
  height: 82px;
  flex-shrink: 0;
  border-radius: 20px;
  background: radial-gradient(circle, #78350f 0%, #291204 100%);
  border: 3px solid #f59e0b;
  box-shadow:
    0 0 20px rgba(245, 158, 11, 0.45),
    inset 0 0 12px rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: visible;
}

.avatar-custom-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 17px;
}

.avatar-default-emoji {
  font-size: 42px;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.7));
}

.avatar-level-badge {
  position: absolute;
  bottom: -8px;
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 100%);
  color: #1a0b02;
  font-family: 'Cinzel', serif;
  font-size: 11px;
  font-weight: 900;
  padding: 1px 9px;
  border-radius: 999px;
  border: 1.5px solid #fef08a;
  box-shadow: 0 3px 8px rgba(0,0,0,0.8);
  white-space: nowrap;
}

.profile-title-box {
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex: 1;
}

.profile-hero-name {
  font-family: 'Cinzel', serif;
  font-size: 22px;
  font-weight: 900;
  letter-spacing: 0.5px;
  background: linear-gradient(90deg, #fef08a 0%, #f59e0b 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 2px 4px rgba(0,0,0,0.8);
}

.profile-role-seal {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(30, 16, 7, 0.85);
  border: 1px solid #78350f;
  border-radius: 8px;
  padding: 3px 10px;
  width: fit-content;
  font-size: 11.5px;
  font-weight: 800;
  color: #fde68a;
}
.profile-role-seal.seal-teacher {
  border-color: #d97706;
  background: rgba(69, 26, 3, 0.85);
  color: #fef08a;
  box-shadow: 0 0 10px rgba(245, 158, 11, 0.25);
}

.avatar-actions-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 2px;
}

.btn-avatar-action {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  font-weight: 800;
  padding: 4px 10px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}
.btn-avatar-action.btn-upload {
  background: linear-gradient(180deg, #3b1e09 0%, #1f0f04 100%);
  border: 1px solid #92400e;
  color: #fef3c7;
}
.btn-avatar-action.btn-upload:hover {
  background: linear-gradient(180deg, #78350f 0%, #451a03 100%);
  border-color: #f59e0b;
  color: #fff;
  transform: translateY(-1px);
}
.btn-avatar-action.btn-reset {
  background: rgba(239, 68, 68, 0.12);
  border: 1px solid #7f1d1d;
  color: #fca5a5;
}
.btn-avatar-action.btn-reset:hover {
  background: rgba(239, 68, 68, 0.25);
  border-color: #ef4444;
  color: #fff;
}

/* ═══ XP SECTION ═══ */
.profile-xp-section {
  background: rgba(20, 11, 4, 0.85);
  border: 1.5px solid #5c2d0c;
  border-radius: 14px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  box-shadow: inset 0 2px 8px rgba(0,0,0,0.8);
}

.xp-labels-row {
  display: flex;
  justify-content: space-between;
  font-family: 'Cinzel', serif;
  font-size: 12px;
  font-weight: 800;
}
.xp-level-title { color: #f59e0b; }
.xp-ratio-text { color: #fed7aa; }

.xp-progress-track {
  width: 100%;
  height: 9px;
  background: rgba(0, 0, 0, 0.75);
  border: 1px solid #451a03;
  border-radius: 999px;
  overflow: hidden;
}
.xp-progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #d97706 0%, #f59e0b 60%, #fef08a 100%);
  border-radius: 999px;
  box-shadow: 0 0 10px rgba(245, 158, 11, 0.6);
  transition: width 0.4s ease;
}
.xp-total-hint {
  font-size: 11px;
  color: #b45309;
  text-align: right;
  font-weight: 700;
}

/* ═══ STATS TABLETS ═══ */
.profile-stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}

.stat-tablet {
  background: linear-gradient(180deg, #221206 0%, #150a03 100%);
  border: 1.5px solid #5c2d0c;
  border-radius: 12px;
  padding: 10px 6px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.6);
  transition: transform 0.2s;
}
.stat-tablet:hover {
  transform: translateY(-2px);
  border-color: #92400e;
}
.tablet-icon { font-size: 18px; }
.tablet-val {
  font-family: 'Cinzel', serif;
  font-size: 13px;
  font-weight: 900;
  color: #fef3c7;
}
.tablet-label {
  font-size: 9px;
  color: #a8a29e;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.3px;
}

/* ═══ SHOWCASED RELIC SECTION ═══ */
.showcased-relic-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: rgba(20, 11, 4, 0.85);
  border: 1.5px solid #5c2d0c;
  border-radius: 14px;
  padding: 12px 14px;
  box-shadow: inset 0 2px 8px rgba(0,0,0,0.7);
}

.section-wood-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}
.header-sigil {
  font-size: 12px;
  color: #d97706;
}
.section-title {
  font-family: 'Cinzel', serif;
  font-size: 11.5px;
  font-weight: 900;
  letter-spacing: 1px;
  color: #f59e0b;
}

.equipped-trophy-pedestal {
  display: flex;
  align-items: center;
  gap: 12px;
  background: linear-gradient(180deg, #2c1607 0%, #170b03 100%);
  border: 1.5px solid #d97706;
  border-radius: 12px;
  padding: 10px 12px;
  box-shadow: 0 0 16px rgba(245, 158, 11, 0.2);
}

.trophy-gem-halo {
  width: 44px;
  height: 44px;
  flex-shrink: 0;
  background: radial-gradient(circle, #78350f 0%, #1a0b02 100%);
  border: 2px solid #f59e0b;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 0 12px rgba(245, 158, 11, 0.4);
}
.trophy-emoji {
  font-size: 24px;
}

.trophy-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.trophy-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
}
.trophy-name {
  font-family: 'Cinzel', serif;
  font-size: 13.5px;
  font-weight: 900;
  color: #fef08a;
}
.trophy-rarity-pill {
  font-size: 9px;
  font-weight: 900;
  background: #15803d;
  color: #fef08a;
  padding: 1px 6px;
  border-radius: 999px;
  border: 1px solid #166534;
}
.trophy-desc {
  font-size: 11px;
  color: #d6d3d1;
  line-height: 1.3;
}

.btn-remove-relic {
  background: rgba(120, 53, 15, 0.35);
  border: 1px solid #92400e;
  border-radius: 8px;
  color: #fde68a;
  font-size: 11px;
  font-weight: 800;
  padding: 5px 10px;
  cursor: pointer;
  transition: all 0.2s;
}
.btn-remove-relic:hover {
  background: rgba(239, 68, 68, 0.25);
  border-color: #ef4444;
  color: #fff;
}

.empty-trophy-pedestal {
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(15, 8, 3, 0.6);
  border: 1px dashed #78350f;
  border-radius: 12px;
  padding: 10px 12px;
}
.empty-pedestal-icon {
  font-size: 26px;
  opacity: 0.5;
}
.empty-pedestal-content {
  flex: 1;
}
.empty-title {
  font-family: 'Cinzel', serif;
  font-size: 12px;
  font-weight: 800;
  color: #a8a29e;
}
.empty-desc {
  font-size: 10.5px;
  color: #78716c;
  line-height: 1.3;
}

.btn-open-vault {
  background: linear-gradient(180deg, #78350f 0%, #451a03 100%);
  border: 1.5px solid #d97706;
  border-radius: 8px;
  color: #fef3c7;
  font-family: 'Cinzel', serif;
  font-size: 11px;
  font-weight: 800;
  padding: 6px 12px;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
}
.btn-open-vault:hover {
  background: linear-gradient(180deg, #b45309 0%, #78350f 100%);
  border-color: #f59e0b;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.35);
}

/* ═══ FOOTER ACTIONS ═══ */
.profile-card-footer {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 4px;
}

.btn-studio-shortcut {
  width: 100%;
  padding: 10px;
  background: linear-gradient(180deg, #78350f 0%, #451a03 100%);
  border: 1.5px solid #f59e0b;
  border-radius: 12px;
  color: #fef08a;
  font-family: 'Cinzel', serif;
  font-size: 13px;
  font-weight: 900;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all 0.2s;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.7);
}
.btn-studio-shortcut:hover {
  transform: translateY(-1px);
  background: linear-gradient(180deg, #92400e 0%, #5c2406 100%);
  border-color: #fef08a;
  box-shadow: 0 6px 18px rgba(245, 158, 11, 0.4);
}

.btn-logout {
  background: none;
  border: 1px solid #5c2d0c;
  border-radius: 10px;
  padding: 8px;
  color: #a8a29e;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: all 0.2s;
}
.btn-logout:hover {
  border-color: #ef4444;
  color: #ef4444;
  background: rgba(239, 68, 68, 0.08);
}
</style>
