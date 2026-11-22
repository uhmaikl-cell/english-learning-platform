import { computed, onUnmounted, ref } from 'vue'
import { usePlayerStore } from '../stores/player'

/**
 * Мини-игра «Крестики-нолики» для реликвии Сердца.
 * Клинки игрока (⚔️) против щитов крупье (🛡️).
 *
 * Логика полностью клиентская; награда за победу и покупка жизни
 * проходят через существующие методы playerStore (tictactoeWin / purchaseLife),
 * поэтому серверные эндпоинты и Pinia не меняются.
 */

const WIN_LINES = [
  [0, 1, 2], [3, 4, 5], [6, 7, 8],
  [0, 3, 6], [1, 4, 7], [2, 5, 8],
  [0, 4, 8], [2, 4, 6]
]

export const useTicTacToe = () => {
  const playerStore = usePlayerStore()

  const board = ref(Array(9).fill(''))
  const status = ref('playing')
  const playerTurn = ref(true)
  const busy = ref(false)
  const notice = ref('')

  let botTimer = null

  const isPlaying = computed(() => status.value === 'playing')

  function reset() {
    clearTimeout(botTimer)
    board.value = Array(9).fill('')
    status.value = 'playing'
    playerTurn.value = true
    busy.value = false
    notice.value = ''
  }

  function winnerOf(cells) {
    for (const [a, b, c] of WIN_LINES) {
      if (cells[a] && cells[a] === cells[b] && cells[a] === cells[c]) {
        return { mark: cells[a], line: [a, b, c] }
      }
    }
    return null
  }

  function finishIfNeeded() {
    const result = winnerOf(board.value)
    if (result) {
      status.value = result.mark === 'X' ? 'player_win' : 'bot_win'
      playerTurn.value = false
      if (result.mark === 'X') {
        // Награда начисляется на сервере, но интерфейс не должен падать
        // при офлайн-режиме: ошибку просто показываем в notice.
        Promise.resolve(playerStore.tictactoeWin?.())
          .then((data) => {
            if (data && typeof data.lives === 'number') {
              notice.value = `Сердце восстановлено: ${data.lives}/5`
            } else {
              notice.value = 'Победа! Сердце отозвалось на удар клинка.'
            }
          })
          .catch(() => {
            notice.value = 'Победа! Но гильдия не смогла начислить награду.'
          })
      } else {
        notice.value = 'Крупье оказался хитрее. Попробуйте новый раунд.'
      }
      return true
    }

    if (board.value.every(Boolean)) {
      status.value = 'draw'
      playerTurn.value = false
      notice.value = 'Ничья: клинки и щиты равны.'
      return true
    }

    return false
  }

  function pickBotMove() {
    const empty = board.value
      .map((cell, index) => (cell ? null : index))
      .filter((index) => index !== null)

    if (!empty.length) return null

    // 1. Победный ход
    for (const index of empty) {
      const probe = [...board.value]
      probe[index] = 'O'
      if (winnerOf(probe)?.mark === 'O') return index
    }

    // 2. Блокировка победного хода игрока
    for (const index of empty) {
      const probe = [...board.value]
      probe[index] = 'X'
      if (winnerOf(probe)?.mark === 'X') return index
    }

    // 3. Центр, затем углы, затем любая клетка
    if (empty.includes(4)) return 4
    const corners = [0, 2, 6, 8].filter((index) => empty.includes(index))
    if (corners.length) return corners[Math.floor(Math.random() * corners.length)]
    return empty[Math.floor(Math.random() * empty.length)]
  }

  function botMove() {
    if (status.value !== 'playing') return
    const index = pickBotMove()
    if (index === null) return
    board.value[index] = 'O'
    busy.value = false
    if (!finishIfNeeded()) {
      playerTurn.value = true
    }
  }

  function playerMove(index) {
    if (status.value !== 'playing' || busy.value || !playerTurn.value) return
    if (index < 0 || index > 8 || board.value[index]) return

    board.value[index] = 'X'
    if (finishIfNeeded()) return

    busy.value = true
    playerTurn.value = false
    botTimer = setTimeout(botMove, 420)
  }

  async function purchaseLife() {
    if (playerStore.xp < 50 || playerStore.lives >= 5) return
    try {
      const data = await playerStore.purchaseLife()
      notice.value = `Сделка заключена: жизней ${data.lives}, опыта ${data.xp}.`
    } catch (error) {
      notice.value = error?.message || 'Гильдия отказала в сделке.'
    }
  }

  onUnmounted(() => clearTimeout(botTimer))

  return {
    board,
    status,
    playerTurn,
    busy,
    notice,
    isPlaying,
    xp: computed(() => playerStore.xp),
    lives: computed(() => playerStore.lives),
    playerMove,
    reset,
    purchaseLife
  }
}

export default useTicTacToe
