import goblinFallback from '../assets/goblin.png'

/**
 * Спрайты трактирщика-гоблина.
 *
 * Контракт для художника: положите PNG с прозрачным фоном в
 * `src/assets/sprites/` со следующими именами —
 *   goblin.png        — обычное состояние (idle)
 *   goblin-happy.png  — радуется (успех, победа в мини-игре)
 *   goblin-angry.png  — злится (ошибка, поражение)
 *   goblin-sad.png    — расстроен (необязательное состояние)
 *
 * Пока файлов нет, компонент автоматически использует старый
 * `src/assets/goblin.png`, поэтому сборка не падает.
 */
const modules = import.meta.glob('../assets/sprites/*.png', {
  eager: true,
  query: '?url',
  import: 'default'
})

function spriteByName(name) {
  const key = Object.keys(modules).find((path) => path.endsWith(`/${name}`))
  return key ? modules[key] : ''
}

const MOOD_FILES = {
  idle: 'goblin.png',
  happy: 'goblin-happy.png',
  angry: 'goblin-angry.png',
  sad: 'goblin-sad.png'
}

export function useGoblinSprite(mood = 'idle') {
  const file = MOOD_FILES[mood] || MOOD_FILES.idle
  return spriteByName(file) || goblinFallback
}

export function goblinSprite(mood = 'idle') {
  return useGoblinSprite(mood)
}

export default useGoblinSprite
