<template>
  <div class="auth-card-container w-full max-w-md mx-auto p-6 sm:p-8 rounded-2xl border border-amber-600/40 bg-[var(--bg-surface)] shadow-2xl relative overflow-hidden backdrop-blur-md">
    <!-- Декоративные элементы фэнтези (заклепки) -->
    <div class="absolute top-2 left-2 w-2 h-2 rounded-full bg-amber-500/60 shadow"></div>
    <div class="absolute top-2 right-2 w-2 h-2 rounded-full bg-amber-500/60 shadow"></div>
    <div class="absolute bottom-2 left-2 w-2 h-2 rounded-full bg-amber-500/60 shadow"></div>
    <div class="absolute bottom-2 right-2 w-2 h-2 rounded-full bg-amber-500/60 shadow"></div>

    <!-- Заголовок формы -->
    <div class="text-center mb-6">
      <div class="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-amber-950/40 border border-amber-500/40 text-3xl mb-3 shadow-inner">
        🗝️
      </div>
      <h2 class="text-2xl font-bold tracking-wide text-amber-500 dark:text-amber-400 font-serif">
        Вход в Гильдию Знаний
      </h2>
      <p class="text-xs sm:text-sm text-[var(--text-muted)] mt-1">
        Назовите свое имя и тайный пароль для входа в залу
      </p>
    </div>

    <!-- Общий баннер ошибок API (HTTP 4xx / 5xx) -->
    <div
      v-if="apiError"
      class="mb-5 p-3.5 rounded-xl border border-red-500/40 bg-red-950/30 text-red-300 text-xs sm:text-sm flex items-start gap-2.5 animate-shake"
    >
      <span class="text-base leading-none">⚠️</span>
      <div class="flex-1 font-medium">{{ apiError }}</div>
    </div>

    <!-- Форма авторизации -->
    <form @submit.prevent="handleLoginSubmit" novalidate class="space-y-4">
      <!-- Поле: Email или имя -->
      <div>
        <label class="block text-xs font-semibold uppercase tracking-wider text-amber-300 dark:text-amber-400 mb-1.5">
          Почтовый свиток (Email)
        </label>
        <div class="relative">
          <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-amber-500/70">
            ✉️
          </span>
          <input
            v-model="form.email"
            type="email"
            autocomplete="email"
            placeholder="wanderer@guild.by"
            class="w-full pl-10 pr-4 py-2.5 rounded-xl border bg-black/20 dark:bg-black/40 text-[var(--text-main)] placeholder-zinc-500 focus:outline-none focus:ring-2 focus:ring-amber-500/50 transition duration-200"
            :class="errors.email ? 'border-red-500/70 focus:border-red-500' : 'border-amber-600/30 focus:border-amber-500'"
            @input="clearFieldError('email')"
          />
        </div>
        <p v-if="errors.email" class="mt-1 text-xs text-red-400 font-medium">
          {{ errors.email }}
        </p>
      </div>

      <!-- Поле: Пароль -->
      <div>
        <div class="flex justify-between items-center mb-1.5">
          <label class="block text-xs font-semibold uppercase tracking-wider text-amber-300 dark:text-amber-400">
            Тайное заклятие (Пароль)
          </label>
        </div>
        <div class="relative">
          <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-amber-500/70">
            🔒
          </span>
          <input
            v-model="form.password"
            :type="showPassword ? 'text' : 'password'"
            autocomplete="current-password"
            placeholder="Минимум 6 символов"
            class="w-full pl-10 pr-10 py-2.5 rounded-xl border bg-black/20 dark:bg-black/40 text-[var(--text-main)] placeholder-zinc-500 focus:outline-none focus:ring-2 focus:ring-amber-500/50 transition duration-200"
            :class="errors.password ? 'border-red-500/70 focus:border-red-500' : 'border-amber-600/30 focus:border-amber-500'"
            @input="clearFieldError('password')"
          />
          <button
            type="button"
            class="absolute inset-y-0 right-0 pr-3.5 flex items-center text-zinc-400 hover:text-amber-400 transition"
            @click="showPassword = !showPassword"
          >
            {{ showPassword ? '👁️' : '🙈' }}
          </button>
        </div>
        <p v-if="errors.password" class="mt-1 text-xs text-red-400 font-medium">
          {{ errors.password }}
        </p>
      </div>

      <!-- Быстрый вход для демонстрации (Студент / Учитель) -->
      <div class="pt-2">
        <p class="text-[10px] font-bold uppercase tracking-wider text-amber-400/70 mb-2">
          Быстрый вход (учебный стенд):
        </p>
        <div class="grid grid-cols-2 gap-2">
          <button
            type="button"
            class="py-2 px-3 rounded-xl border text-xs font-semibold flex items-center justify-center gap-1.5 border-amber-600/35 bg-amber-950/30 text-amber-200 hover:border-amber-400 hover:bg-amber-900/40 transition"
            @click="fillDemo('student@mkp.by', 'student123')"
          >
            <span>🎒</span>
            <span>Студент</span>
          </button>
          <button
            type="button"
            class="py-2 px-3 rounded-xl border text-xs font-semibold flex items-center justify-center gap-1.5 border-purple-500/40 bg-purple-950/30 text-purple-200 hover:border-purple-400 hover:bg-purple-900/40 transition"
            @click="fillDemo('teacher@mkp.by', 'teacher123')"
          >
            <span>🧙‍♂️</span>
            <span>Учитель</span>
          </button>
        </div>
      </div>

      <!-- Кнопка отправки -->
      <button
        type="submit"
        :disabled="authStore.isLoading"
        class="w-full mt-4 py-3 px-4 rounded-xl font-bold tracking-wide text-amber-950 bg-gradient-to-r from-amber-400 via-amber-500 to-amber-600 hover:from-amber-300 hover:to-amber-500 shadow-lg shadow-amber-500/20 active:scale-[0.98] transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 border border-amber-300/40"
      >
        <span v-if="authStore.isLoading" class="animate-spin text-lg">⏳</span>
        <span>{{ authStore.isLoading ? 'Вход в залу...' : 'Войти в залу' }}</span>
      </button>
    </form>

    <!-- Переключение на регистрацию -->
    <div class="mt-6 text-center text-xs text-[var(--text-muted)] pt-4 border-t border-amber-600/20">
      Еще не зарегистрированы в Гильдии?
      <button
        type="button"
        class="ml-1 font-bold text-amber-500 dark:text-amber-400 hover:underline focus:outline-none"
        @click="$emit('switch-to-register')"
      >
        Стать новым путником
      </button>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useAuthStore } from '../../stores/auth'

const emit = defineEmits(['success', 'switch-to-register'])
const authStore = useAuthStore()

const form = reactive({
  email: '',
  password: '',
  role: 'student'
})

const errors = reactive({
  email: '',
  password: ''
})

const apiError = ref('')
const showPassword = ref(false)

function clearFieldError(field) {
  errors[field] = ''
  apiError.value = ''
}

// ── Клиентская валидация формы ───────────────────────────────────────
function validateForm() {
  let isValid = true
  errors.email = ''
  errors.password = ''
  apiError.value = ''

  // Валидация Email / Логина
  if (!form.email || !form.email.trim()) {
    errors.email = 'Укажите адрес почтового свитка (Email)'
    isValid = false
  } else if (form.email.includes('@')) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(form.email.trim())) {
      errors.email = 'Некорректный формат адреса электронной почты'
      isValid = false
    }
  } else if (form.email.trim().length < 3) {
    errors.email = 'Имя пользователя должно содержать не менее 3 символов'
    isValid = false
  }

  // Валидация Пароля
  if (!form.password) {
    errors.password = 'Введите тайное заклятие (пароль)'
    isValid = false
  } else if (form.password.length < 6) {
    errors.password = 'Пароль должен состоять минимум из 6 символов'
    isValid = false
  }

  return isValid
}

function fillDemo(email, password) {
  form.email = email
  form.password = password
  clearFieldError('email')
  clearFieldError('password')
}

// ── Обработчик отправки формы ────────────────────────────────────────
async function handleLoginSubmit() {
  if (!validateForm()) return

  try {
    const result = await authStore.login(form.email, form.password)
    emit('success', result.user)
  } catch (err) {
    apiError.value = err.message || 'Ошибка проверки подлинности (HTTP 401). Проверьте введенные данные.'
  }
}
</script>

<style scoped>
@keyframes shake {
  0%, 100% { transform: translateX(0); }
  20%, 60% { transform: translateX(-4px); }
  40%, 80% { transform: translateX(4px); }
}
.animate-shake {
  animation: shake 0.35s ease-in-out;
}
</style>
