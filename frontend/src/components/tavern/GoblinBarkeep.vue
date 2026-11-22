<template>
  <!-- C:\Users\uhmai\OneDrive\Desktop\misha_practice\english-platform\frontend\src\components\tavern\GoblinBarkeep.vue -->
  <div class="goblin-barkeep" :class="`is-${mood}`" aria-hidden="true">
    <!-- Тёплый ореол от свечей за спиной -->
    <span class="goblin-halo"></span>

    <div class="goblin-crop">
      <img
        :src="sprite"
        alt=""
        class="goblin-sprite"
        draggable="false"
      />
    </div>

    <!-- Контактная тень на стойке -->
    <span class="goblin-contact-shadow"></span>

    <!-- Кромка стойки: скрывает нижний срез спрайта, «ставит» гоблина за бар -->
    <span class="goblin-counter-lip"></span>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { goblinSprite } from '../../composables/useGoblinSprite'

const props = defineProps({
  mood: {
    type: String,
    default: 'idle',
    validator: (value) => ['idle', 'happy', 'angry', 'sad'].includes(value)
  }
})

/**
 * Спрайт подбирается автоматически: если в src/assets/sprites лежит
 * goblin-happy.png / goblin-angry.png, они подхватятся без правок кода.
 */
const sprite = computed(() => goblinSprite(props.mood))
</script>

<style scoped>
.goblin-barkeep {
  position: relative;
  height: 100%;
  width: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  pointer-events: auto;
  isolation: isolate;
}

.goblin-halo {
  position: absolute;
  left: 50%;
  bottom: 12%;
  width: 150%;
  height: 90%;
  transform: translateX(-50%);
  background: radial-gradient(
    ellipse at 50% 55%,
    rgba(245, 158, 11, 0.24) 0%,
    rgba(180, 83, 9, 0.1) 38%,
    transparent 70%
  );
  filter: blur(6px);
  z-index: 0;
  pointer-events: none;
}

.goblin-crop {
  position: relative;
  z-index: 1;
  width: 100%;
  height: 100%;
  overflow: hidden;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  transition: transform 0.35s cubic-bezier(0.16, 1, 0.3, 1), filter 0.35s ease;
  transform-origin: bottom center;
}

.goblin-sprite {
  width: 100%;
  height: auto;
  max-width: none;
  object-fit: contain;
  object-position: top center;
  transform-origin: bottom center;
  user-select: none;
  -webkit-user-drag: none;
  filter: drop-shadow(0 18px 26px rgba(0, 0, 0, 0.75)) saturate(1.04) contrast(1.02);
  animation: goblin-breathe 4.2s ease-in-out infinite;
}

/* Реакция на наведение: трактирщик чуть подаётся вперёд */
.goblin-barkeep:hover .goblin-crop {
  transform: translateY(-6px) scale(1.035) rotate(-1.2deg);
  filter: brightness(1.07) drop-shadow(0 0 22px rgba(245, 158, 11, 0.35));
}

/* Настроение меняет характер дыхания */
.goblin-barkeep.is-happy .goblin-sprite {
  animation: goblin-happy 1.5s ease-in-out infinite;
}
.goblin-barkeep.is-angry .goblin-crop {
  transform: rotate(1deg);
}
.goblin-barkeep.is-angry .goblin-sprite {
  animation: goblin-angry 0.9s ease-in-out infinite;
  filter: drop-shadow(0 18px 26px rgba(0, 0, 0, 0.75)) saturate(1.15) hue-rotate(-6deg);
}
.goblin-barkeep.is-sad .goblin-crop {
  transform: translateY(4px);
}

.goblin-contact-shadow {
  position: absolute;
  left: 50%;
  bottom: 2px;
  width: 62%;
  height: 16px;
  transform: translateX(-50%);
  border-radius: 999px;
  background: radial-gradient(ellipse at center, rgba(0, 0, 0, 0.75), transparent 70%);
  filter: blur(3px);
  z-index: 2;
  pointer-events: none;
}

.goblin-counter-lip {
  position: absolute;
  left: 50%;
  bottom: -4px;
  width: 132%;
  height: 15px;
  transform: translateX(-50%);
  border-radius: 3px 3px 5px 5px;
  background:
    linear-gradient(180deg, #5b2d0d 0%, #3a1b06 40%, #1c0c02 100%),
    repeating-linear-gradient(90deg, transparent 0 38px, rgba(0, 0, 0, 0.35) 39px);
  border-top: 1px solid rgba(254, 230, 138, 0.35);
  box-shadow:
    0 10px 18px rgba(0, 0, 0, 0.85),
    inset 0 1px 0 rgba(255, 236, 170, 0.25);
  z-index: 3;
  pointer-events: none;
}

@keyframes goblin-breathe {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-3px) scale(1.012); }
}

@keyframes goblin-happy {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  30% { transform: translateY(-8px) rotate(-1.5deg); }
  60% { transform: translateY(-2px) rotate(1.5deg); }
}

@keyframes goblin-angry {
  0%, 100% { transform: translateX(0) rotate(0deg); }
  25% { transform: translateX(-3px) rotate(-0.6deg); }
  75% { transform: translateX(3px) rotate(0.6deg); }
}

@media (prefers-reduced-motion: reduce) {
  .goblin-sprite,
  .goblin-barkeep.is-happy .goblin-sprite,
  .goblin-barkeep.is-angry .goblin-sprite {
    animation: none !important;
  }
  .goblin-crop {
    transition: none;
  }
}
</style>
