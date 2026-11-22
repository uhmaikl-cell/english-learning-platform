<template>
  <div class="auth-card-container w-full max-w-md mx-auto p-6 sm:p-8 rounded-2xl border border-amber-600/40 bg-[var(--bg-surface)] shadow-2xl relative overflow-hidden backdrop-blur-md">
    <!-- Декоративные элементы фэнтези -->
    <div class="absolute top-2 left-2 w-2 h-2 rounded-full bg-amber-500/60 shadow"></div>
    <div class="absolute top-2 right-2 w-2 h-2 rounded-full bg-amber-500/60 shadow"></div>
    <div class="absolute bottom-2 left-2 w-2 h-2 rounded-full bg-amber-500/60 shadow"></div>
    <div class="absolute bottom-2 right-2 w-2 h-2 rounded-full bg-amber-500/60 shadow"></div>

    <!-- Заголовок формы -->
    <div class="text-center mb-6">
      <div class="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-amber-950/40 border border-amber-500/40 text-3xl mb-3 shadow-inner">
        📜
      </div>
      <h2 class="text-2xl font-bold tracking-wide text-amber-500 dark:text-amber-400 font-serif">
        Вступление в Гильдию
      </h2>
      <p class="text-xs sm:text-sm text-[var(--text-muted)] mt-1">
        Впишите свое имя в реестр искателей знаний
      </p>
    </div>

    <!-- Общий баннер ошибок API -->
    <div
      v-if="apiError"
      class="mb-5 p-3.5 rounded-xl border border-red-500/40 bg-red-950/30 text-red-300 text-xs sm:text-sm flex items-start gap-2.5 animate-shake"
    >
      <span class="text-base leading-none">⚠️</span>
      <div class="flex-1 font-medium">{{ apiError }}</div>
    </div>

    <!-- Форма регистрации -->
    <form @submit.prevent="handleRegisterSubmit" novalidate class="space-y-4">
      <!-- Поле: Имя путешественника (Username) -->
      <div>
        <label class="block text-xs font-semibold uppercase tracking-wider text-amber-300 dark:text-amber-400 mb-1.5">
          Имя путешественника (Логин)
        </label>
        <div class="relative">
          <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-amber-500/70">
            👤
          </span>
          <input
            v-model="form.username"
            type="text"
            autocomplete="nickname"
            placeholder="Рыцарь Алекс"
            class="w-full pl-10 pr-4 py-2.5 rounded-xl border bg-black/20 dark:bg-black/40 text-[var(--text-main)] placeholder-zinc-500 focus:outline-none focus:ring-2 focus:ring-amber-500/50 transition duration-200"
            :class="errors.username ? 'border-red-500/70 focus:border-red-500' : 'border-amber-600/30 focus:border-amber-500'"
            @input="clearFieldError('username')"
          />
        </div>
        <p v-if="errors.username" class="mt-1 text-xs text-red-400 font-medium">
          {{ errors.username }}
        </p>
      </div>

      <!-- Поле: Почтовый свиток (Email) -->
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
        <label class="block text-xs font-semibold uppercase tracking-wider text-amber-300 dark:text-amber-400 mb-1.5">
          Тайное заклятие (Пароль)
        </label>
        <div class="relative">
          <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-amber-500/70">
            🔒
          </span>
          <input
            v-model="form.password"
            :type="showPassword ? 'text' : 'password'"
            autocomplete="new-password"
            placeholder="Не менее 6 символов"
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

      <!-- Поле: Подтверждение пароля -->
      <div>
        <label class="block text-xs font-semibold uppercase tracking-wider text-amber-300 dark:text-amber-400 mb-1.5">
          Повторите заклятие
        </label>
        <div class="relative">
          <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-amber-500/70">
            🛡️
          </span>
          <input
            v-model="form.confirmPassword"
            :type="showPassword ? 'text' : 'password'"
            autocomplete="new-password"
            placeholder="Повторите введенный пароль"
            class="w-full pl-10 pr-4 py-2.5 rounded-xl border bg-black/20 dark:bg-black/40 text-[var(--text-main)] placeholder-zinc-500 focus:outline-none focus:ring-2 focus:ring-amber-500/50 transition duration-200"
            :class="errors.confirmPassword ? 'border-red-500/70 focus:border-red-500' : 'border-amber-600/30 focus:border-amber-500'"
            @input="clearFieldError('confirmPassword')"
          />
        </div>
        <p v-if="errors.confirmPassword" class="mt-1 text-xs text-red-400 font-medium">
          {{ errors.confirmPassword }}
        </p>
      </div>

      <!-- Выбор роли -->
      <div>
        <label class="block text-xs font-semibold uppercase tracking-wider text-amber-300 dark:text-amber-400 mb-1.5">
          Путь служения в Гильдии
        </label>
        <div class="grid grid-cols-2 gap-2">
          <button
            type="button"
            class="py-2.5 px-3 rounded-xl border text-xs font-medium flex items-center justify-center gap-2 transition"
            :class="form.role === 'student' ? 'bg-amber-600/30 border-amber-500 text-amber-300 shadow' : 'border-zinc-700/60 bg-black/20 text-zinc-400 hover:border-zinc-500'"
            @click="form.role = 'student'"
          >
            <span>🎒</span>
            <div class="text-left">
              <div class="font-bold">Ученик</div>
              <div class="text-[10px] text-zinc-400">Изучение курсов</div>
            </div>
          </button>
          <button
            type="button"
            class="py-2.5 px-3 rounded-xl border text-xs font-medium flex items-center justify-center gap-2 transition"
            :class="form.role === 'teacher' ? 'bg-amber-600/30 border-amber-500 text-amber-300 shadow' : 'border-zinc-700/60 bg-black/20 text-zinc-400 hover:border-zinc-500'"
            @click="form.role = 'teacher'"
          >
            <span>🧙‍♂️</span>
            <div class="text-left">
              <div class="font-bold">Наставник</div>
              <div class="text-[10px] text-zinc-400">Создание уроков</div>
            </div>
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
        <span>{{ authStore.isLoading ? 'Скрепление печатями...' : 'Вступить в Гильдию' }}</span>
      </button>
    </form>

    <!-- Переключение на вход -->
    <div class="mt-6 text-center text-xs text-[var(--text-muted)] pt-4 border-t border-amber-600/20">
      Уже состоите в Гильдии?
      <button
        type="button"
        class="ml-1 font-bold text-amber-500 dark:text-amber-400 hover:underline focus:outline-none"
        @click="$emit('switch-to-login')"
      >
        Войти под своим именем
      </button>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useAuthStore } from '../../stores/auth'

const emit = defineEmits(['success', 'switch-to-login'])
const authStore = useAuthStore()

const form = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  role: 'student'
})

const errors = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: ''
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
  errors.username = ''
  errors.email = ''
  errors.password = ''
  errors.confirmPassword = ''
  apiError.value = ''

  // Валидация Username
  if (!form.username || !form.username.trim()) {
    errors.username = 'Укажите ваше имя или никнейм'
    isValid = false
  } else if (form.username.trim().length < 2) {
    errors.username = 'Имя должно содержать не менее 2 символов'
    isValid = false
  }

  // Валидация Email
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!form.email || !form.email.trim()) {
    errors.email = 'Укажите адрес почтового свитка (Email)'
    isValid = false
  } else if (!emailRegex.test(form.email.trim())) {
    errors.email = 'Некорректный адрес электронной почты'
    isValid = false
  }

  // Валидация Пароля
  if (!form.password) {
    errors.password = 'Придумайте тайное заклятие (пароль)'
    isValid = false
  } else if (form.password.length < 6) {
    errors.password = 'Пароль должен состоять минимум из 6 символов'
    isValid = false
  }

  // Валидация повтора пароля
  if (form.password !== form.confirmPassword) {
    errors.confirmPassword = 'Пароли не совпадают'
    isValid = false
  }

  return isValid
}

// ── Обработчик отправки формы ────────────────────────────────────────
async function handleRegisterSubmit() {
  if (!validateForm()) return

  try {
    const result = await authStore.register(
      form.email,
      form.username,
      form.password,
      form.role
    )
    emit('success', result.user)
  } catch (err) {
    apiError.value = err.message || 'Ошибка регистрации (HTTP 400). Возможно, данный email уже занят.'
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
