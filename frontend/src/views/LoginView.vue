<template>
  <div class="min-h-screen w-full flex items-center justify-center p-4 bg-[var(--bg-app)] app-wood-background relative">
    <!-- Кнопка переключения темы в углу страницы входа -->
    <div class="absolute top-4 right-4 z-20">
      <ThemeToggle />
    </div>

    <!-- Контейнер формы авторизации -->
    <div class="w-full max-w-md z-10 animate-fade-in">
      <LoginForm
        @success="handleAuthSuccess"
        @switch-to-register="$router.push('/register')"
      />
    </div>
  </div>
</template>

<script setup>
import { useRouter, useRoute } from 'vue-router'
import LoginForm from '../components/auth/LoginForm.vue'
import ThemeToggle from '../components/common/ThemeToggle.vue'

const router = useRouter()
const route = useRoute()

function handleAuthSuccess(user) {
  const redirectTarget = route.query.redirect || '/'
  router.push(redirectTarget)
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
