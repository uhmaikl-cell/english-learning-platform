<template>
  <Transition name="modal-fade">
    <div
      v-if="open"
      class="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 p-4 backdrop-blur-md"
      role="dialog"
      aria-modal="true"
      aria-labelledby="out-of-lives-title"
    >
      <div
        class="relative w-full max-w-md overflow-hidden rounded-3xl border border-red-500/50 bg-[linear-gradient(180deg,#24100c_0%,#140705_60%,#0a0302_100%)] p-6 sm:p-8 text-center shadow-[0_30px_90px_rgba(0,0,0,0.95),0_0_50px_rgba(239,68,68,0.3),inset_0_1px_0_rgba(255,255,255,0.08)]"
      >
        <!-- Фоновое красное свечение -->
        <div class="pointer-events-none absolute -top-24 left-1/2 -translate-x-1/2 h-48 w-48 rounded-full bg-red-600/25 blur-3xl" aria-hidden="true"></div>

        <!-- Иконка разбитого сердца с пульсацией -->
        <div class="mx-auto mb-4 flex h-20 w-20 items-center justify-center rounded-3xl border border-red-500/60 bg-red-950/70 text-4xl shadow-[0_0_25px_rgba(239,68,68,0.4)] animate-pulse">
          💔
        </div>

        <h3 id="out-of-lives-title" class="font-['Cinzel',serif] text-xl sm:text-2xl font-black uppercase tracking-wider text-red-200 drop-shadow">
          Жизни исчерпаны!
        </h3>

        <p class="mt-2 text-xs sm:text-sm leading-relaxed text-amber-100/70">
          Вы исчерпали все <strong class="text-red-400">5 сердец</strong> в текущем испытании. Чтобы продолжить бой, восстановите здоровье за счет накопленного опыта.
        </p>

        <!-- Текущий баланс XP -->
        <div class="my-5 flex items-center justify-center gap-2 rounded-2xl border border-amber-600/30 bg-black/40 py-2.5 px-4">
          <span class="text-base">💎</span>
          <span class="text-xs font-semibold text-amber-200/80">Ваш текущий баланс:</span>
          <span class="font-['Cinzel',serif] text-sm font-black text-amber-300">{{ currentXp }} XP</span>
        </div>

        <!-- Ошибка нехватки опыта (HTTP 400) -->
        <div
          v-if="errorMessage"
          class="mb-4 rounded-xl border border-red-400/40 bg-red-950/70 p-3 text-xs leading-snug text-red-200 shadow-[0_0_15px_rgba(239,68,68,0.25)]"
        >
          <div class="flex items-center justify-center gap-1.5 font-bold mb-1">
            <span>⚠️</span>
            <span>Недостаточно опыта!</span>
          </div>
          {{ errorMessage }}
        </div>

        <!-- Кнопки действий -->
        <div class="space-y-3">
          <!-- Кнопка покупки +1 жизни за 50 XP -->
          <button
            type="button"
            class="flex min-h-[50px] w-full items-center justify-center gap-2 rounded-2xl border border-amber-400 bg-gradient-to-r from-amber-600 via-amber-500 to-amber-600 px-6 py-3.5 font-['Cinzel',serif] text-xs sm:text-sm font-black uppercase tracking-wider text-amber-950 shadow-[0_0_25px_rgba(245,158,11,0.4)] transition-all duration-300 hover:brightness-110 hover:shadow-[0_0_35px_rgba(245,158,11,0.6)] active:scale-95 disabled:cursor-not-allowed disabled:opacity-50"
            :disabled="buying"
            @click="buyLife"
          >
            <span v-if="buying" class="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent"></span>
            <span v-else class="text-base">❤️</span>
            <span>{{ buying ? 'Приобретаем...' : 'Восстановить (+1 ❤️ за 50 XP)' }}</span>
          </button>

          <!-- Кнопка возврата к карте уроков -->
          <button
            type="button"
            class="w-full rounded-xl border border-amber-700/40 bg-amber-950/40 px-4 py-2.5 font-['Cinzel',serif] text-xs font-bold text-amber-200/70 transition-all duration-200 hover:border-amber-400/60 hover:text-amber-100 active:scale-95"
            @click="$emit('exit')"
          >
            Отступить в таверну (к дорожке)
          </button>
        </div>

        <p class="mt-4 text-[10px] text-amber-200/40">
          💡 Жизни также пассивно регенерируют по 1 сердцу каждые 4 часа.
        </p>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed } from 'vue'
import axios from '../../api/axios'
import { usePlayerStore } from '../../stores/player'

const props = defineProps({
  open: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['exit', 'refilled'])

const playerStore = usePlayerStore()
const buying = ref(false)
const errorMessage = ref('')

const currentXp = computed(() => playerStore.xp ?? 0)

async function buyLife() {
  if (buying.value) return
  buying.value = true
  errorMessage.value = ''

  try {
    const res = await axios.post('/api/user/buy-life', {})
    if (res.data?.lives !== undefined) {
      playerStore.setLives(res.data.lives)
    }
    if (res.data?.xp !== undefined) {
      playerStore.setXp(res.data.xp)
    }
    emit('refilled', res.data)
  } catch (error) {
    if (error.response?.status === 400) {
      errorMessage.value =
        error.response?.data?.detail ||
        `Требуется 50 XP для покупки одного сердца. Ваш баланс: ${currentXp.value} XP.`
    } else {
      errorMessage.value = 'Сбой сети при обращении к серверу. Попробуйте снова.'
    }
  } finally {
    buying.value = false
  }
}
</script>

<style scoped>
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
</style>
