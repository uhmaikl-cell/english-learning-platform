// C:\Users\uhmai\OneDrive\Desktop\misha_practice\frontend\src\composables\useSound.js
// Звуковое сопровождение платформы на основе Web Audio API.
// Один общий AudioContext на всё приложение: браузеры ограничивают их количество,
// а повторное создание контекста на каждый клик приводит к утечкам и щелчкам.
import { ref } from 'vue'

const STORAGE_KEY = 'mkp.sound.muted'
const MASTER_VOLUME = 0.62

const isMuted = ref(false)

if (typeof window !== 'undefined') {
  try {
    isMuted.value = window.localStorage.getItem(STORAGE_KEY) === '1'
  } catch (e) {
    /* приватный режим может запрещать localStorage */
  }
}

let audioCtx = null
let masterGain = null

// Ленивая инициализация: контекст создаётся только после первого действия пользователя,
// иначе Chrome/Safari блокируют автозапуск звука.
function ensureAudioContext() {
  if (typeof window === 'undefined') return null
  const AudioCtx = window.AudioContext || window.webkitAudioContext
  if (!AudioCtx) return null

  if (!audioCtx) {
    audioCtx = new AudioCtx()
    masterGain = audioCtx.createGain()
    masterGain.gain.value = MASTER_VOLUME
    masterGain.connect(audioCtx.destination)
  }

  if (audioCtx.state === 'suspended') {
    audioCtx.resume().catch(() => {})
  }

  return audioCtx
}

// Универсальный тон с ADSR-огибающей: атака 20 мс, экспоненциальное затухание.
// slideTo позволяет получить «скользящий» звук ошибки или перелистывания.
function tone(ctx, { freq, start = 0, duration = 0.16, type = 'sine', gain = 0.18, slideTo = null }) {
  if (!ctx || !masterGain) return

  const osc = ctx.createOscillator()
  const env = ctx.createGain()
  const t0 = ctx.currentTime + start
  const tEnd = t0 + duration

  osc.type = type
  osc.frequency.setValueAtTime(freq, t0)
  if (slideTo) {
    osc.frequency.exponentialRampToValueAtTime(Math.max(1, slideTo), tEnd)
  }

  env.gain.setValueAtTime(0.0001, t0)
  env.gain.exponentialRampToValueAtTime(gain, t0 + Math.min(0.02, duration / 3))
  env.gain.exponentialRampToValueAtTime(0.0001, tEnd)

  osc.connect(env)
  env.connect(masterGain)
  osc.start(t0)
  osc.stop(tEnd + 0.03)
}

function playPreset(ctx, preset) {
  if (preset === 'click') {
    tone(ctx, { freq: 760, duration: 0.045, type: 'square', gain: 0.05 })
  } else if (preset === 'select') {
    tone(ctx, { freq: 520, duration: 0.09, type: 'triangle', gain: 0.12, slideTo: 720 })
  } else if (preset === 'pair') {
    tone(ctx, { freq: 660, duration: 0.11, type: 'sine', gain: 0.15 })
    tone(ctx, { freq: 990, start: 0.08, duration: 0.14, type: 'sine', gain: 0.13 })
  } else if (preset === 'unpair' || preset === 'pop') {
    tone(ctx, { freq: 440, duration: 0.1, type: 'triangle', gain: 0.1, slideTo: 240 })
  } else if (preset === 'correct') {
    // Мажорное арпеджио C5–E5–G5 + искра октавой выше
    tone(ctx, { freq: 523.25, duration: 0.16, type: 'triangle', gain: 0.16 })
    tone(ctx, { freq: 659.25, start: 0.09, duration: 0.18, type: 'triangle', gain: 0.15 })
    tone(ctx, { freq: 783.99, start: 0.18, duration: 0.24, type: 'triangle', gain: 0.14 })
    tone(ctx, { freq: 1567.98, start: 0.27, duration: 0.18, type: 'sine', gain: 0.06 })
  } else if (preset === 'wrong') {
    // Нисходящий «глухой» тон: сигнализирует ошибку, но не раздражает
    tone(ctx, { freq: 196, duration: 0.3, type: 'sawtooth', gain: 0.11, slideTo: 110 })
    tone(ctx, { freq: 98, start: 0.02, duration: 0.32, type: 'sine', gain: 0.1 })
  } else if (preset === 'fanfare') {
    // Финальная фанфара урока: C5–E5–G5–C6
    tone(ctx, { freq: 523.25, duration: 0.18, type: 'triangle', gain: 0.17 })
    tone(ctx, { freq: 659.25, start: 0.11, duration: 0.18, type: 'triangle', gain: 0.16 })
    tone(ctx, { freq: 783.99, start: 0.22, duration: 0.2, type: 'triangle', gain: 0.15 })
    tone(ctx, { freq: 1046.5, start: 0.33, duration: 0.46, type: 'triangle', gain: 0.16 })
    tone(ctx, { freq: 1567.98, start: 0.46, duration: 0.4, type: 'sine', gain: 0.06 })
  } else if (preset === 'tick') {
    tone(ctx, { freq: 1180, duration: 0.04, type: 'square', gain: 0.04 })
  } else if (preset === 'levelup') {
    tone(ctx, { freq: 392, duration: 0.16, type: 'sine', gain: 0.14 })
    tone(ctx, { freq: 587.33, start: 0.12, duration: 0.18, type: 'sine', gain: 0.14 })
    tone(ctx, { freq: 783.99, start: 0.24, duration: 0.34, type: 'triangle', gain: 0.14 })
  } else if (preset === 'tease') {
    // Озорная «дразнилка» трактирщика: пружинистый подскок и носовой перелив.
    // Короткая, мультяшная, но не громче остальных UI-звуков.
    tone(ctx, { freq: 720, duration: 0.09, type: 'square', gain: 0.055, slideTo: 960 })
    tone(ctx, { freq: 1080, start: 0.08, duration: 0.11, type: 'triangle', gain: 0.12, slideTo: 1440 })
    tone(ctx, { freq: 1440, start: 0.18, duration: 0.12, type: 'sine', gain: 0.1, slideTo: 880 })
    tone(ctx, { freq: 620, start: 0.29, duration: 0.18, type: 'triangle', gain: 0.11, slideTo: 1240 })
    tone(ctx, { freq: 310, start: 0.02, duration: 0.22, type: 'sawtooth', gain: 0.035, slideTo: 420 })
  }
}

function setMuted(value) {
  isMuted.value = Boolean(value)
  try {
    window.localStorage.setItem(STORAGE_KEY, isMuted.value ? '1' : '0')
  } catch (e) {
    /* игнорируем недоступное хранилище */
  }
}

function toggleMute() {
  setMuted(!isMuted.value)
  if (!isMuted.value) playSound('select')
}

function playSound(type = 'click') {
  if (isMuted.value) return
  const ctx = ensureAudioContext()
  if (!ctx) return
  try {
    playPreset(ctx, type)
  } catch (e) {
    /* звук не является критичным для работы интерфейса */
  }
}

// Короткая тактильная отдача для мобильных устройств (не поддерживается на iOS)
function vibrate(pattern = 10) {
  try {
    if (typeof navigator !== 'undefined' && navigator.vibrate) navigator.vibrate(pattern)
  } catch (e) {
    /* haptics are optional */
  }
}

function speakText(text, rate = 1.0) {
  if (typeof window === 'undefined' || !window.speechSynthesis) return
  const clean = String(text || '').replace(/[«»"]/g, '').trim()
  if (!clean) return

  window.speechSynthesis.cancel()
  const utter = new SpeechSynthesisUtterance(clean)
  utter.lang = 'en-US'

  const voices = window.speechSynthesis.getVoices?.() || []
  const englishVoice = voices.find((voice) => /^en(-|_)/i.test(voice.lang))
  if (englishVoice) utter.voice = englishVoice

  utter.rate = Math.min(1.4, Math.max(0.5, Number(rate) || 1))
  utter.pitch = 1
  window.speechSynthesis.speak(utter)
}

export function useSound() {
  return { playSound, speakText, vibrate, isMuted, toggleMute, setMuted }
}
