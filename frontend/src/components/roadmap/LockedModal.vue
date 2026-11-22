<template>
  <Teleport to="body">
    <transition name="modal-fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 z-[320] flex items-center justify-center overflow-y-auto p-4 bg-black/75 backdrop-blur-sm"
        @click.self="$emit('close')"
      >
      <div
        class="w-full max-w-md rounded-3xl border border-amber-700/60 bg-[linear-gradient(180deg,#2c1a0d_0%,#1a0e06_55%,#0f0703_100%)] text-amber-50 shadow-[0_30px_80px_rgba(0,0,0,.9),inset_0_1px_0_rgba(255,255,255,.07)] p-6 sm:p-7 relative overflow-hidden transform transition-all animate-scale-up"
      >
        <!-- Фоновое свечение замка -->
        <div class="absolute -top-12 -right-12 w-32 h-32 bg-amber-500/10 rounded-full blur-2xl pointer-events-none"></div>

        <!-- Верхняя плашка с замком -->
        <div class="flex items-center gap-3.5 mb-4">
          <div class="w-12 h-12 rounded-2xl bg-amber-950/80 border border-amber-500/50 text-amber-400 flex items-center justify-center text-2xl shadow-inner">
            🔒
          </div>
          <div>
            <span class="text-xs font-bold text-amber-500 uppercase tracking-wider block">
              Машина состояний (State Machine)
            </span>
            <h3 class="text-lg font-bold font-serif text-amber-50">
              Урок заблокирован
            </h3>
          </div>
        </div>

        <!-- Текстовое пояснение причины блокировки -->
        <div class="p-4 rounded-2xl bg-black/25 border border-amber-600/20 text-xs sm:text-sm text-amber-100/60 leading-relaxed mb-5">
          <p class="mb-2">
            Доступ к испытанию
            <strong class="text-amber-400">«{{ lesson?.title || 'Выбранный урок' }}»</strong>
            временно ограничен.
          </p>
          <p>
            Образовательная платформа требует последовательного прохождения материала. Завершите все предшествующие этапы дорожки курса, чтобы разблокировать доступ к данному модулю.
          </p>
        </div>

        <!-- Инфографика награды -->
        <div class="flex items-center justify-between text-xs px-2 mb-6 text-amber-100/60">
          <span>Награда за прохождение:</span>
          <span class="font-bold text-amber-400">⚡ +{{ lesson?.xp || 100 }} XP</span>
        </div>

        <!-- Кнопка закрытия модального окна -->
        <div class="flex items-center justify-end gap-3">
          <button
            type="button"
            class="w-full py-3 px-5 rounded-2xl font-bold text-xs sm:text-sm bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-400 hover:to-amber-500 text-amber-950 shadow-lg shadow-amber-500/20 active:scale-95 transition"
            @click="$emit('close')"
          >
            Понятно, продолжить путь
          </button>
        </div>
      </div>
      </div>
    </transition>
  </Teleport>
</template>

<script setup>
defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  lesson: {
    type: Object,
    default: null
  }
})

defineEmits(['close'])
</script>

<style scoped>
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

@keyframes scaleUp {
  0% {
    opacity: 0;
    transform: scale(0.95);
  }
  100% {
    opacity: 1;
    transform: scale(1);
  }
}

.animate-scale-up {
  animation: scaleUp 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}
</style>
