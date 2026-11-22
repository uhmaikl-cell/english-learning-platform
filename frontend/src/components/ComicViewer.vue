<template>
  <!-- Full-screen comic viewer overlay that launches after A1/A2 final lesson -->
  <div class="comic-overlay" @keydown.esc="$emit('close')">
    <div class="comic-window">
      <!-- Top bar -->
      <div class="comic-topbar">
        <div class="comic-title-area">
          <span class="comic-badge">📖 Комикс</span>
          <h3 class="comic-title">{{ title }}</h3>
        </div>
        <button class="comic-close" @click="$emit('close')">✕ Закрыть</button>
      </div>

      <!-- Comic frame (slide) -->
      <div class="comic-stage" :style="{ background: currentFrame.bg || '#1a1a2e' }">
        <!-- Panel image / illustration (emoji art) -->
        <div class="comic-panel" :class="'panel-style-' + ((currentSlide % 4) + 1)">
          <div class="panel-art">{{ currentFrame.art }}</div>
        </div>

        <!-- Speech bubble -->
        <div class="speech-bubble" :class="currentFrame.bubblePos || 'bubble-right'">
          <div class="bubble-speaker" v-if="currentFrame.speaker">
            <span class="speaker-avatar">{{ currentFrame.speakerIcon || '👤' }}</span>
            <strong>{{ currentFrame.speaker }}</strong>
          </div>
          <p class="bubble-text">{{ currentFrame.text }}</p>
          <div class="bubble-tail"></div>
        </div>
      </div>

      <!-- Navigation -->
      <div class="comic-nav">
        <button class="comic-btn comic-prev" :disabled="currentSlide === 0" @click="prevSlide">
          ← Назад
        </button>

        <!-- Dots -->
        <div class="comic-dots">
          <span
            v-for="(_, idx) in frames"
            :key="idx"
            :class="['comic-dot', { active: idx === currentSlide }]"
            @click="goToSlide(idx)"
          ></span>
        </div>

        <button
          class="comic-btn comic-next"
          @click="nextOrFinish"
        >
          {{ currentSlide === frames.length - 1 ? '🎉 Завершить!' : 'Дальше →' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  title: { type: String, default: 'Приключение на английском' },
  frames: {
    type: Array,
    default: () => [
      {
        art: '🌍✈️',
        bg: '#0f3460',
        speaker: 'Alex',
        speakerIcon: '👨‍🎓',
        text: 'Hello! I want to learn English. Can you help me?',
        bubblePos: 'bubble-right'
      },
      {
        art: '📚🌟',
        bg: '#16213e',
        speaker: 'Teacher',
        speakerIcon: '👩‍🏫',
        text: 'Of course! First, let\'s practice simple phrases. Repeat after me: "How are you?"',
        bubblePos: 'bubble-left'
      },
      {
        art: '🗣️💬',
        bg: '#1a1a2e',
        speaker: 'Alex',
        speakerIcon: '👨‍🎓',
        text: 'How are you? I\'m fine, thank you! This is fun!',
        bubblePos: 'bubble-right'
      },
      {
        art: '🏆🎉',
        bg: '#0d1b2a',
        speaker: 'Teacher',
        speakerIcon: '👩‍🏫',
        text: 'Excellent! You\'ve completed your first lesson. Keep it up — great things await you!',
        bubblePos: 'bubble-left'
      }
    ]
  }
})
const emit = defineEmits(['close'])

const currentSlide = ref(0)
const currentFrame = computed(() => props.frames[currentSlide.value] || {})

const prevSlide = () => { if (currentSlide.value > 0) currentSlide.value-- }
const nextOrFinish = () => {
  if (currentSlide.value < props.frames.length - 1) {
    currentSlide.value++
  } else {
    emit('close')
  }
}
const goToSlide = (idx) => { currentSlide.value = idx }
</script>

<style scoped>
.comic-overlay {
  position: fixed; inset: 0; z-index: 500;
  background: rgba(0,0,0,0.85); display: flex;
  align-items: center; justify-content: center;
  backdrop-filter: blur(6px);
  animation: fade-in 0.3s ease;
}
.comic-window {
  width: 100%; max-width: 720px; max-height: 92vh;
  background: #12121f; border-radius: 20px; overflow: hidden;
  box-shadow: 0 30px 80px rgba(0,0,0,0.7);
  display: flex; flex-direction: column;
  animation: slide-up 0.35s cubic-bezier(0.34,1.56,0.64,1);
}

/* Top bar */
.comic-topbar {
  display: flex; justify-content: space-between; align-items: center;
  padding: 14px 20px; background: rgba(255,255,255,0.05);
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.comic-title-area { display: flex; align-items: center; gap: 10px; }
.comic-badge {
  background: linear-gradient(135deg, #4f46e5, #06b6d4);
  color: #fff; padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 800;
}
.comic-title { color: #fff; font-size: 15px; font-weight: 700; }
.comic-close {
  background: rgba(255,255,255,0.1); border: none; color: rgba(255,255,255,0.7);
  padding: 6px 14px; border-radius: 999px; cursor: pointer; font-size: 13px; font-weight: 600;
  transition: background 0.2s;
}
.comic-close:hover { background: rgba(239,68,68,0.3); color: #fff; }

/* Stage */
.comic-stage {
  flex: 1; position: relative; min-height: 340px; display: flex;
  align-items: center; justify-content: center; overflow: hidden; gap: 24px; padding: 32px;
  transition: background 0.5s ease;
}

/* Decorative panel */
.comic-panel {
  flex-shrink: 0; width: 160px; height: 220px; border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  border: 4px solid rgba(255,255,255,0.15); position: relative;
}
.panel-style-1 { background: rgba(79,70,229,0.25); }
.panel-style-2 { background: rgba(6,182,212,0.25); transform: rotate(-3deg); }
.panel-style-3 { background: rgba(16,185,129,0.25); transform: rotate(2deg); }
.panel-style-4 { background: rgba(245,158,11,0.25); }
.panel-art { font-size: 72px; text-align: center; line-height: 1; }

/* Speech bubble */
.speech-bubble {
  flex: 1; background: #fff; border-radius: 16px; padding: 20px 22px;
  color: #1e1e2e; position: relative; box-shadow: 0 8px 24px rgba(0,0,0,0.3);
  max-width: 380px;
}
.bubble-speaker { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.speaker-avatar { font-size: 22px; }
.bubble-speaker strong { font-size: 14px; color: #4f46e5; font-weight: 800; }
.bubble-text { font-size: 18px; line-height: 1.55; color: #1a1a2e; font-weight: 600; }

/* Bubble tail */
.speech-bubble.bubble-right::before {
  content: ''; position: absolute; left: -16px; top: 28px;
  border: 8px solid transparent; border-right-color: #fff;
}
.speech-bubble.bubble-left::before {
  content: ''; position: absolute; right: -16px; top: 28px;
  border: 8px solid transparent; border-left-color: #fff;
}

/* Navigation */
.comic-nav {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 24px; background: rgba(255,255,255,0.04);
  border-top: 1px solid rgba(255,255,255,0.08);
}
.comic-btn {
  background: linear-gradient(135deg, #4f46e5, #06b6d4);
  color: #fff; border: none; padding: 10px 24px; border-radius: 999px;
  font-weight: 700; font-size: 14px; cursor: pointer; transition: all 0.2s;
}
.comic-btn:disabled { opacity: 0.35; cursor: default; }
.comic-btn:not(:disabled):hover { transform: translateY(-2px); box-shadow: 0 4px 14px rgba(79,70,229,0.4); }
.comic-dots { display: flex; gap: 8px; align-items: center; }
.comic-dot {
  width: 10px; height: 10px; border-radius: 50%;
  background: rgba(255,255,255,0.25); cursor: pointer; transition: all 0.2s;
}
.comic-dot.active { background: #4f46e5; transform: scale(1.3); }

@keyframes fade-in { from { opacity: 0; } to { opacity: 1; } }
@keyframes slide-up { from { transform: translateY(40px) scale(0.96); opacity: 0; } to { transform: translateY(0) scale(1); opacity: 1; } }
</style>
