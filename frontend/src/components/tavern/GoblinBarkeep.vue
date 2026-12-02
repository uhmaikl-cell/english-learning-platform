<template>
  <div
    class="goblin-barkeep"
    :class="[
      `is-${mood}`,
      {
        'is-interactive': interactive,
        'is-teasing': isTeasing,
        'is-poked': clickFx === 'bounce',
        'is-annoyed': clickFx === 'shake'
      }
    ]"
    :role="interactive ? 'button' : undefined"
    :tabindex="interactive ? 0 : undefined"
    :aria-label="interactive ? 'Гримток, трактирщик. Нажмите несколько раз — он любит внимание.' : undefined"
    @click="handleClick"
    @keydown.enter.prevent="handleClick"
    @keydown.space.prevent="handleClick"
  >
    <!-- Тёплый ореол от свечей за спиной -->
    <span class="goblin-halo" aria-hidden="true"></span>

    <!-- Мультяшные искры вокруг головы в режиме рожицы -->
    <span v-if="isTeasing" :key="burstKey" class="goblin-sparks" aria-hidden="true">
      <i v-for="n in 10" :key="n" :style="{ '--i': n }"></i>
    </span>

    <div class="goblin-crop">
      <img
        :src="sprite"
        alt=""
        class="goblin-sprite"
        draggable="false"
      />
    </div>

    <!-- Фэнтези-облачко с репликой -->
    <Transition name="goblin-bubble">
      <div
        v-if="bubbleText"
        class="goblin-bubble"
        :class="`is-${bubbleTone}`"
        aria-live="polite"
      >
        <span class="bubble-rune" aria-hidden="true">✦</span>
        <span>{{ bubbleText }}</span>
        <span class="bubble-tail" aria-hidden="true"></span>
      </div>
    </Transition>

    <!-- Контактная тень на стойке -->
    <span class="goblin-contact-shadow" aria-hidden="true"></span>

    <!-- Кромка стойки: скрывает нижний срез спрайта, «ставит» гоблина за бар -->
    <span class="goblin-counter-lip" aria-hidden="true"></span>
  </div>
</template>

<script setup>
import { computed, onUnmounted, ref } from 'vue'
import { GOBLIN_TEASE_SRC, goblinSprite } from '../../composables/useGoblinSprite'
import { useSound } from '../../composables/useSound'

const props = defineProps({
  mood: {
    type: String,
    default: 'idle',
    validator: (value) => ['idle', 'happy', 'angry', 'sad'].includes(value)
  },
  interactive: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['roast'])

const { playSound, vibrate } = useSound()

const clickCount = ref(0)
const isTeasing = ref(false)
const bubbleText = ref('')
const bubbleTone = ref('friendly')
const clickFx = ref('')
const burstKey = ref(0)

const FRIENDLY = [
  'Выбирай колоду, путник!',
  'Сегодня отличный день для английского!',
  'Эль свежий, карты тасуются — начнём?'
]

const ANNOYED = [
  'Эй, аккуратнее с фартуком!',
  'Тыкать в трактирщика — плохая примета!',
  'У меня и без тебя дел по горло, герой.'
]

const TEASE = [
  'Бе-е-е! Лучше бы на карты так быстро жал!',
  'У-у-у, какой нетерпеливый! Иди учи Present Perfect!',
  'Хватит тыкать, а то спрячу словарь!',
  'Ещё раз ткнёшь — расскажу про Irregular Verbs!'
]

let idleTimer = null
let bubbleTimer = null
let teaseTimer = null
let fxTimer = null
let roastTimer = null

const sprite = computed(() => (
  isTeasing.value ? GOBLIN_TEASE_SRC : goblinSprite(props.mood)
))

function pick(list) {
  return list[Math.floor(Math.random() * list.length)]
}

function showBubble(text, tone, ttl = 3200) {
  bubbleText.value = text
  bubbleTone.value = tone
  clearTimeout(bubbleTimer)
  bubbleTimer = setTimeout(() => { bubbleText.value = '' }, ttl)
}

function resetClicks() {
  clickCount.value = 0
  isTeasing.value = false
  clickFx.value = ''
  bubbleText.value = ''
}

function triggerTease() {
  isTeasing.value = true
  clickFx.value = ''
  burstKey.value += 1
  showBubble(pick(TEASE), 'tease', 2400)
  playSound('tease')
  vibrate([12, 30, 16])

  if (clickCount.value > 0 && clickCount.value % 10 === 0) {
    emit('roast', clickCount.value)
    clearTimeout(roastTimer)
    roastTimer = setTimeout(() => { /* allow the next milestone to fire */ }, 8000)
  }

  clearTimeout(teaseTimer)
  teaseTimer = setTimeout(() => { isTeasing.value = false }, 2200)
}

function handleClick() {
  if (!props.interactive) return

  clickCount.value += 1
  clearTimeout(idleTimer)
  idleTimer = setTimeout(resetClicks, 3500)

  // Повторный спам во время рожицы просто продлевает представление.
  if (isTeasing.value) {
    triggerTease()
    return
  }

  if (clickCount.value >= 5) {
    triggerTease()
    return
  }

  playSound('click')
  vibrate(8)

  if (clickCount.value <= 2) {
    clickFx.value = 'bounce'
    showBubble(pick(FRIENDLY), 'friendly')
  } else {
    clickFx.value = 'shake'
    showBubble(pick(ANNOYED), 'annoyed')
  }

  clearTimeout(fxTimer)
  fxTimer = setTimeout(() => { clickFx.value = '' }, 480)
}

onUnmounted(() => {
  clearTimeout(idleTimer)
  clearTimeout(bubbleTimer)
  clearTimeout(teaseTimer)
  clearTimeout(fxTimer)
  clearTimeout(roastTimer)
})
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
  -webkit-tap-highlight-color: transparent;
}

.goblin-barkeep.is-interactive {
  cursor: pointer;
  touch-action: manipulation;
  user-select: none;
}

.goblin-barkeep.is-interactive:focus-visible {
  outline: 2px solid rgba(253, 230, 138, 0.85);
  outline-offset: 6px;
  border-radius: 18px;
}

.goblin-halo {
  position: absolute;
  left: 50%;
  bottom: 10%;
  width: 160%;
  height: 94%;
  transform: translateX(-50%);
  background:
    radial-gradient(ellipse at 50% 55%, rgba(255, 196, 70, 0.32) 0%, rgba(245, 158, 11, 0.14) 38%, transparent 70%);
  filter: blur(8px);
  z-index: 0;
  pointer-events: none;
  transition: opacity 0.35s ease, background 0.35s ease;
}

.is-teasing .goblin-halo {
  background:
    radial-gradient(ellipse at 50% 50%, rgba(255, 217, 112, 0.44) 0%, rgba(94, 234, 212, 0.16) 45%, transparent 72%);
}

.goblin-crop {
  position: relative;
  z-index: 1;
  width: 100%;
  height: 100%;
  overflow: visible;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  transition: transform 0.35s cubic-bezier(0.16, 1, 0.3, 1), filter 0.35s ease;
  transform-origin: bottom center;
}

.goblin-sprite {
  height: 100%;
  width: auto;
  max-width: 112%;
  object-fit: contain;
  object-position: bottom center;
  transform-origin: bottom center;
  user-select: none;
  -webkit-user-drag: none;
  filter:
    drop-shadow(0 18px 26px rgba(40, 18, 4, 0.55))
    drop-shadow(0 0 18px rgba(255, 196, 70, 0.28))
    saturate(1.08)
    contrast(1.03)
    brightness(1.04);
  animation: goblin-breathe 3.5s ease-in-out infinite;
}

/* Реакция на наведение: трактирщик чуть подаётся вперёд */
@media (hover: hover) {
  .goblin-barkeep.is-interactive:hover .goblin-crop {
    transform: translateY(-6px) scale(1.035) rotate(-1.2deg);
  }
  .goblin-barkeep.is-interactive:hover .goblin-sprite {
    filter:
      drop-shadow(0 20px 28px rgba(40, 18, 4, 0.5))
      drop-shadow(0 0 26px rgba(255, 217, 112, 0.55))
      saturate(1.12)
      brightness(1.07);
  }
}

/* ── Отклик на 1–2 клика: дружелюбный подскок ───────────────────── */
.is-poked .goblin-crop {
  animation: goblin-poke 0.46s cubic-bezier(0.34, 1.56, 0.64, 1);
}

/* ── Отклик на 3–4 клика: нетерпеливая тряска ──────────────────── */
.is-annoyed .goblin-crop {
  animation: goblin-nudge 0.42s ease-in-out;
}

/* ── РЕЖИМ РОЖИЦЫ: упругая тряска и увеличение ─────────────────── */
.is-teasing .goblin-crop {
  animation: goblin-tease-shake 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) 3;
}

.is-teasing .goblin-sprite {
  filter:
    drop-shadow(0 18px 26px rgba(40, 18, 4, 0.5))
    drop-shadow(0 0 30px rgba(255, 217, 112, 0.72))
    drop-shadow(0 0 46px rgba(94, 234, 212, 0.34))
    saturate(1.16)
    brightness(1.08);
  animation: none;
}

/* Настроение меняет характер дыхания */
.is-happy .goblin-sprite {
  animation: goblin-happy 1.5s ease-in-out infinite;
}
.is-angry .goblin-sprite {
  animation: goblin-angry 0.9s ease-in-out infinite;
  filter:
    drop-shadow(0 18px 26px rgba(40, 18, 4, 0.55))
    drop-shadow(0 0 20px rgba(239, 68, 68, 0.35))
    saturate(1.15);
}
.is-sad .goblin-crop {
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
  background: radial-gradient(ellipse at center, rgba(0, 0, 0, 0.7), transparent 70%);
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
    linear-gradient(180deg, #7a3f16 0%, #4e270c 40%, #2a1406 100%),
    repeating-linear-gradient(90deg, transparent 0 38px, rgba(0, 0, 0, 0.35) 39px);
  border-top: 1px solid rgba(255, 236, 170, 0.55);
  box-shadow:
    0 10px 18px rgba(0, 0, 0, 0.7),
    inset 0 1px 0 rgba(255, 236, 170, 0.35);
  z-index: 3;
  pointer-events: none;
}

/* ── Искры пасхалки ─────────────────────────────────────────────── */
.goblin-sparks {
  position: absolute;
  left: 50%;
  top: 17%;
  z-index: 5;
  width: 0;
  height: 0;
  pointer-events: none;
}

.goblin-sparks i {
  position: absolute;
  left: 0;
  top: 0;
  width: 8px;
  height: 8px;
  background: radial-gradient(circle at 35% 30%, #fffbe8, #ffd970 45%, #f59e0b 80%);
  clip-path: polygon(50% 0%, 61% 35%, 100% 50%, 61% 65%, 50% 100%, 39% 65%, 0% 50%, 39% 35%);
  filter: drop-shadow(0 0 6px rgba(255, 217, 112, 0.95));
  opacity: 0;
  animation: spark-burst 0.85s ease-out forwards;
  animation-delay: calc(var(--i) * 18ms);
}

@keyframes spark-burst {
  0% {
    opacity: 0;
    transform: rotate(calc(var(--i) * 36deg)) translateY(-6px) scale(0.2);
  }
  30% { opacity: 1; }
  100% {
    opacity: 0;
    transform: rotate(calc(var(--i) * 36deg)) translateY(-72px) scale(1);
  }
}

/* ── Облачко с репликой ─────────────────────────────────────────── */
.goblin-bubble {
  position: absolute;
  left: 50%;
  bottom: calc(100% - 14px);
  z-index: 20;
  width: max-content;
  max-width: min(260px, 72vw);
  transform: translateX(-50%);
  border-radius: 14px;
  border: 1px solid rgba(146, 64, 14, 0.9);
  background:
    linear-gradient(180deg, #fff8e3 0%, #f8ecc9 55%, #ecd39b 100%);
  padding: 8px 12px 9px;
  color: #4a2408;
  font-size: 11.5px;
  font-weight: 800;
  line-height: 1.35;
  text-align: center;
  box-shadow:
    0 14px 26px -10px rgba(0, 0, 0, 0.75),
    inset 0 1px 0 rgba(255, 255, 255, 0.9),
    0 0 22px -6px rgba(255, 191, 36, 0.75);
  pointer-events: none;
}

.goblin-bubble.is-annoyed {
  border-color: rgba(180, 83, 9, 0.95);
  background: linear-gradient(180deg, #ffe9c7 0%, #f3cf93 55%, #d9a961 100%);
}

.goblin-bubble.is-tease {
  border-color: rgba(251, 191, 36, 0.95);
  background: linear-gradient(180deg, #fffbe8 0%, #ffe9a8 48%, #ffcf6b 100%);
  box-shadow:
    0 14px 26px -10px rgba(0, 0, 0, 0.75),
    inset 0 1px 0 rgba(255, 255, 255, 0.95),
    0 0 28px -4px rgba(255, 217, 112, 0.95),
    0 0 42px -12px rgba(94, 234, 212, 0.55);
}

.bubble-rune {
  margin-right: 4px;
  color: #b45309;
  font-size: 10px;
}

.bubble-tail {
  position: absolute;
  left: 50%;
  bottom: -7px;
  width: 14px;
  height: 14px;
  transform: translateX(-50%) rotate(45deg);
  background: #ecd39b;
  border-right: 1px solid rgba(146, 64, 14, 0.9);
  border-bottom: 1px solid rgba(146, 64, 14, 0.9);
  border-radius: 0 0 3px 0;
}

.bubble-tail::after {
  content: '';
  position: absolute;
  inset: 1px 1px 0 0;
  background: #f8ecc9;
}

.goblin-bubble-enter-active,
.goblin-bubble-leave-active {
  transition: opacity 0.22s ease, transform 0.24s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.goblin-bubble-enter-from,
.goblin-bubble-leave-to {
  opacity: 0;
  transform: translate(-50%, 8px) scale(0.9);
}

@keyframes goblin-breathe {
  0%, 100% { transform: translateY(0) scaleY(1); }
  50% { transform: translateY(-2px) scaleY(1.015); }
}

@keyframes goblin-poke {
  0%, 100% { transform: translateY(0) scale(1); }
  35% { transform: translateY(-12px) scale(1.035, 0.985); }
  65% { transform: translateY(-3px) scale(0.99, 1.02); }
}

@keyframes goblin-nudge {
  0%, 100% { transform: translateX(0) rotate(0deg); }
  20% { transform: translateX(-5px) rotate(-0.8deg); }
  45% { transform: translateX(5px) rotate(0.8deg); }
  70% { transform: translateX(-3px) rotate(-0.4deg); }
}

@keyframes goblin-tease-shake {
  0%, 100% { transform: scale(1) rotate(0deg); }
  20% { transform: scale(1.07) rotate(-3deg); }
  40% { transform: scale(1.05) rotate(3deg); }
  60% { transform: scale(1.08) rotate(-2deg); }
  80% { transform: scale(1.04) rotate(2deg); }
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
  .goblin-barkeep.is-angry .goblin-sprite,
  .is-teasing .goblin-crop,
  .is-poked .goblin-crop,
  .is-annoyed .goblin-crop,
  .goblin-sparks i {
    animation: none !important;
  }
  .goblin-crop,
  .goblin-bubble-enter-active,
  .goblin-bubble-leave-active {
    transition: none;
  }
}
</style>
