<template>
  <div class="modal-overlay" :class="{ 'gate-mode': isGate }" @click.self="handleBackdropClick">
    <div class="modal-window auth-fantasy-window">
      <!-- Decorative Brass Rivets -->
      <div class="modal-rivet r-tl"></div>
      <div class="modal-rivet r-tr"></div>
      <div class="modal-rivet r-bl"></div>
      <div class="modal-rivet r-br"></div>

      <!-- Grand Tavern Gate Header -->
      <div class="auth-header">
        <div class="auth-seal-icon">🗝️</div>
        <div class="auth-title-stack">
          <span class="auth-eyebrow">ТАВЕРНА «РЖАВАЯ РУНА»</span>
          <h3 class="auth-title">{{ mode === 'login' ? 'ВХОД ДЛЯ ПУТНИКОВ' : 'РЕГИСТРАЦИЯ В ГИЛЬДИИ' }}</h3>
          <p class="auth-subtitle">Назовите свое имя и тайный пароль, чтобы войти в залу</p>
        </div>
        <button
          v-if="!isGate"
          class="auth-close-btn"
          @click="$emit('close')"
          title="Закрыть"
        >✕</button>
      </div>

      <!-- Mode Selector Tabs (Login vs Register) -->
      <div class="auth-tabs">
        <button
          type="button"
          :class="['auth-tab-btn', { active: mode === 'login' }]"
          @click="mode = 'login'"
        >
          <span class="tab-sigil">⚔️</span>
          <span>Войти в залу</span>
        </button>
        <button
          type="button"
          :class="['auth-tab-btn', { active: mode === 'register' }]"
          @click="mode = 'register'"
        >
          <span class="tab-sigil">📜</span>
          <span>Новый путник</span>
        </button>
      </div>

      <form class="auth-form" @submit.prevent="handleSubmit">
        <!-- Error Banner with Cursed Skull Styling -->
        <div v-if="error" class="auth-error-banner">
          <span class="error-skull">💀</span>
          <span class="error-msg">{{ error }}</span>
        </div>

        <div class="form-group">
          <label class="form-label">
            <span class="label-rune">✉️</span>
            <span>Почтовый свиток (Email или имя)</span>
          </label>
          <input
            v-model="form.email"
            type="text"
            required
            class="fantasy-input"
            placeholder="wanderer@mkp.by или любое имя (напр. admin)"
          />
        </div>

        <div class="form-group">
          <label class="form-label">
            <span class="label-rune">🔒</span>
            <span>Тайное заклятие (Пароль)</span>
          </label>
          <input
            v-model="form.password"
            type="password"
            required
            class="fantasy-input"
            placeholder="Любой пароль"
          />
        </div>

        <!-- Role Selection (Student vs Teacher) - Available in both Login and Register modes -->
        <div class="form-group">
          <label class="form-label">
            <span class="label-rune">👑</span>
            <span>Ранг в гильдии (Роль)</span>
          </label>
          <div class="role-selector-grid">
            <label
              class="role-card-option"
              :class="{ 'is-selected': form.role === 'student' }"
            >
              <input v-model="form.role" type="radio" value="student" class="sr-only" />
              <span class="role-icon">🎒</span>
              <div class="role-desc">
                <strong class="role-name">Ученик (Странник)</strong>
                <span class="role-info">Прохождение уроков, босс-файты, сбор артефактов</span>
              </div>
            </label>

            <label
              class="role-card-option"
              :class="{ 'is-selected': form.role === 'teacher' }"
            >
              <input v-model="form.role" type="radio" value="teacher" class="sr-only" />
              <span class="role-icon">🔮</span>
              <div class="role-desc">
                <strong class="role-name">Учитель (Архимаг)</strong>
                <span class="role-info">Доступ к Мастерской, конструктор колод и управление</span>
              </div>
            </label>
          </div>
        </div>

        <!-- Submit Button -->
        <button type="submit" class="btn-auth-submit">
          <span class="btn-ornament">⚜</span>
          <span>{{ mode === 'login' ? 'Войти в залу' : 'Вступить в гильдию' }}</span>
          <span class="btn-ornament">⚜</span>
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  initialError: { type: String, default: '' },
  isGate: { type: Boolean, default: false }
})
const emit = defineEmits(['close', 'submit'])

const mode = ref('login')
const error = ref(props.initialError)
const form = ref({ email: '', password: '', role: 'student' })

const handleBackdropClick = () => {
  if (!props.isGate) {
    emit('close')
  }
}

const handleSubmit = () => {
  error.value = ''
  const cleanEmail = form.value.email.trim() || 'wanderer@tavern.guild'
  const cleanPassword = form.value.password || '123'
  emit('submit', {
    mode: mode.value,
    email: cleanEmail,
    password: cleanPassword,
    role: form.value.role || 'student'
  })
}

// Allow parent to set error after async failure
defineExpose({
  setError: (msg) => { error.value = msg }
})
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(3, 1, 1, 0.78);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 500;
  backdrop-filter: blur(8px);
  padding: 16px;
}
.modal-overlay.gate-mode {
  background:
    radial-gradient(circle at 50% 40%, rgba(245, 158, 11, 0.08) 0%, rgba(15, 8, 3, 0.94) 70%, #030101 100%),
    url('/tavern_bg.jpg') center center / cover no-repeat;
  backdrop-filter: blur(4px);
}

.auth-fantasy-window {
  background:
    radial-gradient(ellipse at 50% 10%, rgba(245, 158, 11, 0.08) 0%, rgba(20, 10, 5, 0.96) 75%),
    #130a04;
  border: 3px solid #78350f;
  outline: 1.5px solid rgba(245, 158, 11, 0.4);
  border-radius: 14px;
  box-shadow:
    0 25px 60px rgba(0, 0, 0, 0.95),
    inset 0 0 35px rgba(0, 0, 0, 0.85),
    0 0 30px rgba(245, 158, 11, 0.2);
  width: 100%;
  max-width: 480px;
  max-height: 94vh;
  overflow-y: auto;
  position: relative;
  animation: auth-gate-in 0.32s cubic-bezier(0.34, 1.56, 0.64, 1);
}

/* Corner Rivets */
.modal-rivet {
  position: absolute;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #fde68a 0%, #b45309 60%, #451a03 100%);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
  z-index: 10;
}
.r-tl { top: 9px; left: 10px; }
.r-tr { top: 9px; right: 10px; }
.r-bl { bottom: 9px; left: 10px; }
.r-br { bottom: 9px; right: 10px; }

/* Header */
.auth-header {
  padding: 24px 26px 18px;
  background: linear-gradient(180deg, #2c160a 0%, #170b04 100%);
  border-bottom: 2px solid #5a290c;
  display: flex;
  align-items: center;
  gap: 16px;
  position: relative;
}
.auth-seal-icon {
  font-size: 34px;
  filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.8));
}
.auth-title-stack {
  flex: 1;
}
.auth-eyebrow {
  font-family: 'Cinzel', serif;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.16em;
  color: #f59e0b;
  text-shadow: 0 0 8px rgba(245, 158, 11, 0.4);
}
.auth-title {
  font-family: 'Cinzel', serif;
  font-size: 19px;
  font-weight: 900;
  color: #fef3c7;
  letter-spacing: 0.05em;
  margin: 2px 0 0;
  text-shadow: 0 2px 6px rgba(0, 0, 0, 0.9);
}
.auth-subtitle {
  font-size: 12px;
  color: #c4ab89;
  margin: 3px 0 0;
}

.auth-close-btn {
  background: rgba(45, 20, 8, 0.7);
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
.auth-close-btn:hover {
  background: #78350f;
  color: #fff;
  border-color: #f59e0b;
}

/* Tabs */
.auth-tabs {
  display: flex;
  background: #100803;
  border-bottom: 2px solid #5a290c;
}
.auth-tab-btn {
  flex: 1;
  background: none;
  border: none;
  padding: 13px 16px;
  font-family: 'Cinzel', serif;
  font-weight: 800;
  font-size: 13.5px;
  letter-spacing: 0.05em;
  color: #9c8266;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-bottom: 3px solid transparent;
  transition: all 0.22s;
}
.auth-tab-btn.active {
  color: #fef3c7;
  background: rgba(120, 53, 15, 0.25);
  border-bottom-color: #f59e0b;
  text-shadow: 0 0 10px rgba(245, 158, 11, 0.5);
}
.tab-sigil {
  font-size: 15px;
}

/* Form */
.auth-form {
  padding: 22px 26px 26px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.auth-error-banner {
  background: rgba(185, 28, 28, 0.18);
  border: 1.5px solid #dc2626;
  border-radius: 8px;
  padding: 10px 14px;
  display: flex;
  align-items: center;
  gap: 10px;
  color: #fca5a5;
  font-size: 13px;
  font-weight: 700;
  box-shadow: 0 0 16px rgba(220, 38, 38, 0.3);
}
.error-skull {
  font-size: 18px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.form-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12.5px;
  font-weight: 700;
  color: #e2cbb0;
  letter-spacing: 0.03em;
}
.label-rune {
  font-size: 14px;
}

.fantasy-input {
  width: 100%;
  padding: 11px 14px;
  border: 1.5px solid #6d3311;
  border-radius: 6px;
  background: #140904;
  color: #fef3c7;
  font-size: 14px;
  font-family: inherit;
  box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.8);
  transition: all 0.2s;
}
.fantasy-input:focus {
  outline: none;
  border-color: #f59e0b;
  box-shadow: 0 0 12px rgba(245, 158, 11, 0.35), inset 0 2px 6px rgba(0, 0, 0, 0.8);
}

/* Role Selector Grid */
.role-selector-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.role-card-option {
  border: 1.5px solid #5a290c;
  border-radius: 8px;
  background: rgba(25, 12, 6, 0.7);
  padding: 10px 12px;
  cursor: pointer;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  transition: all 0.2s;
}
.role-card-option:hover {
  border-color: #b45309;
  background: rgba(120, 53, 15, 0.2);
}
.role-card-option.is-selected {
  border-color: #f59e0b;
  background: rgba(245, 158, 11, 0.14);
  box-shadow: 0 0 14px rgba(245, 158, 11, 0.25);
}
.role-icon {
  font-size: 24px;
  flex-shrink: 0;
}
.role-desc {
  display: flex;
  flex-direction: column;
}
.role-name {
  font-size: 12.5px;
  color: #fef3c7;
}
.role-info {
  font-size: 10.5px;
  color: #a89178;
  line-height: 1.3;
  margin-top: 2px;
}

/* Submit Button */
.btn-auth-submit {
  width: 100%;
  margin-top: 4px;
  padding: 13px 20px;
  background: linear-gradient(180deg, #f59e0b 0%, #b45309 60%, #78350f 100%);
  border: 2px solid #fde68a;
  border-radius: 8px;
  color: #1a0b02;
  font-family: 'Cinzel', serif;
  font-weight: 900;
  font-size: 14px;
  letter-spacing: 0.08em;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  box-shadow:
    0 6px 20px rgba(245, 158, 11, 0.4),
    inset 0 1px 2px rgba(255, 255, 255, 0.5);
  transition: all 0.2s;
}
.btn-auth-submit:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 26px rgba(245, 158, 11, 0.6);
  filter: brightness(1.08);
}
.btn-ornament {
  font-size: 16px;
  color: #78350f;
}

/* Quick Demo Logins */
.quick-login-box {
  margin-top: 6px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.quick-divider {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.1em;
  color: #8c6a49;
}
.quick-divider::before,
.quick-divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent 0%, #5a290c 50%, transparent 100%);
}
.quick-btns {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.btn-demo-pill {
  padding: 9px 12px;
  border-radius: 6px;
  font-weight: 700;
  font-size: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: all 0.2s;
  background: #1c0e06;
  border: 1.5px solid #5a290c;
  color: #e2cbb0;
}
.btn-demo-pill:hover {
  transform: translateY(-2px);
  border-color: #f59e0b;
  color: #fff;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.6);
}
.demo-student:hover {
  border-color: #f59e0b;
}
.demo-teacher:hover {
  border-color: #a855f7;
}

@keyframes auth-gate-in {
  from {
    transform: translateY(30px) scale(0.95);
    opacity: 0;
  }
  to {
    transform: translateY(0) scale(1);
    opacity: 1;
  }
}
</style>
