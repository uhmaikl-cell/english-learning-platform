<template>
  <button
    type="button"
    class="add-to-dict-btn inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-bold transition-all duration-300 active:scale-95 disabled:cursor-not-allowed"
    :class="[
      isSaved
        ? 'border-emerald-500/50 bg-emerald-500/20 text-emerald-300 shadow-[0_0_12px_rgba(16,185,129,0.3)]'
        : 'border-amber-600/40 bg-amber-950/40 text-amber-200 hover:border-amber-400 hover:bg-amber-900/50 hover:text-amber-100'
    ]"
    :disabled="loading || isSaved"
    :title="isSaved ? 'Уже в словаре' : 'Сохранить слово в персональный словарь'"
    @click="saveToDictionary"
  >
    <span v-if="loading" class="h-3.5 w-3.5 animate-spin rounded-full border-2 border-current border-t-transparent"></span>
    <span v-else class="text-sm" aria-hidden="true">{{ isSaved ? '✓' : '📖' }}</span>
    <span>{{ isSaved ? 'В словаре' : 'В словарь' }}</span>
  </button>
</template>

<script setup>
import { ref } from 'vue'
import axios from '../../api/axios'

const props = defineProps({
  word: {
    type: String,
    required: true
  },
  translation: {
    type: String,
    default: ''
  },
  context: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['saved'])

const loading = ref(false)
const isSaved = ref(false)

async function saveToDictionary() {
  if (!props.word || isSaved.value || loading.value) return
  loading.value = true

  try {
    const payload = {
      word: props.word.trim(),
      translation: props.translation?.trim() || props.word.trim(),
      context: props.context?.trim() || ''
    }

    // Попытка сохранения через эндпоинт /api/vocabulary с фолбэком на /api/dictionary
    try {
      await axios.post('/api/vocabulary', payload)
    } catch {
      await axios.post('/api/dictionary', payload)
    }

    isSaved.value = true
    emit('saved', payload)
  } catch (error) {
    console.error('[AddToDictionaryBtn] Ошибка добавления слова:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.add-to-dict-btn {
  backdrop-filter: blur(4px);
}
</style>
