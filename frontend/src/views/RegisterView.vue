<template>
  <div class="min-h-screen w-full flex items-center justify-center p-4 bg-[var(--bg-app)] app-wood-background relative">
    <!-- Кнопка переключения темы в углу страницы регистрации -->
    <div class="absolute top-4 right-4 z-20">
      <ThemeToggle />
    </div>

    <!-- Контейнер формы регистрации -->
    <div class="w-full max-w-md z-10 animate-fade-in my-6">
      <RegisterForm
        @success="handleRegisterSuccess"
        @switch-to-login="$router.push('/login')"
      />
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import RegisterForm from '../components/auth/RegisterForm.vue'
import ThemeToggle from '../components/common/ThemeToggle.vue'

const router = useRouter()

function handleRegisterSuccess(user) {
  router.push('/')
}
</script>

<style scoped>
.animate-fade-in {
  animation: fadeIn 0.4s ease-out;
}
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
