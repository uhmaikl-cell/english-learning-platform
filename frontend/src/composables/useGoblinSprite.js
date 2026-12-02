import goblinFallback from '../assets/goblin.png'
import goblinTeaseFallback from '../assets/goblin_tease.png'

/**
 * Спрайты трактирщика-гоблина Гримтока.
 *
 * Основные ассеты лежат в `frontend/public/assets/`:
 *   goblin_idle.png  — добродушный трактирщик в кожаном фартуке;
 *   goblin_tease.png — пасхалка: тянет уши и показывает язык.
 *
 * Дополнительные настроения (happy / angry / sad) намеренно используют
 * тот же яркий спрайт: характер эмоции передаётся анимацией и подсветкой,
 * поэтому старый гоблин со скриншотов больше нигде не появляется.
 */
const asset = (file) => `${import.meta.env.BASE_URL}assets/${file}`

export const GOBLIN_IDLE_SRC = asset('goblin_idle.png')
export const GOBLIN_TEASE_SRC = asset('goblin_tease.png')

const SPRITES = {
  idle: GOBLIN_IDLE_SRC,
  tease: GOBLIN_TEASE_SRC,
  happy: GOBLIN_IDLE_SRC,
  angry: GOBLIN_IDLE_SRC,
  sad: GOBLIN_IDLE_SRC,
  almost: GOBLIN_IDLE_SRC
}

export function useGoblinSprite(mood = 'idle') {
  return SPRITES[mood] || goblinFallback
}

export function goblinSprite(mood = 'idle') {
  return useGoblinSprite(mood)
}

/** Мгновенная смена эмоции: прогреваем tease-спрайт ещё до первого клика. */
export function preloadGoblinSprites() {
  if (typeof window === 'undefined') return
  const sources = [GOBLIN_IDLE_SRC, GOBLIN_TEASE_SRC, goblinFallback, goblinTeaseFallback]
  for (const src of sources) {
    const img = new Image()
    img.decoding = 'async'
    img.src = src
  }
}

export default useGoblinSprite
