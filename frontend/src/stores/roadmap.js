import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import apiClient from '../api/axios'

/**
 * Хранилище дорожки обучения (Learning Path / Roadmap Store) для Дня 13.
 * Управляет каталогом уровней сложности (A1, A2, B1, B2, C1),
 * загрузкой дерева тем с бэкенда FastAPI (/api/lessons/tree),
 * вычислением прогресса учащегося и модальной защитой заблокированных тем.
 */
export const useRoadmapStore = defineStore('roadmap', () => {
  // ── Состояние (State) ────────────────────────────────────────────────
  const activeLevel = ref('A1')
  const roadmapTree = ref([])
  const isLoading = ref(false)
  const error = ref(null)

  // Модальное окно защиты заблокированного урока
  const showLockedModal = ref(false)
  const lockedLesson = ref(null)

  // Активная сессия урока (для запуска квиза)
  const selectedLesson = ref(null)
  const showLessonSession = ref(false)

  // Каталог поддерживаемых уровней сложности с метаданными
  const levels = [
    {
      id: 'A1',
      code: 'A1',
      name: 'Таверна Новичков',
      subtitle: 'Базовые фразы, артикли, to be',
      icon: '🍺',
      badge: 'Начальный',
      totalLessons: 6
    },
    {
      id: 'A2',
      code: 'A2',
      name: 'Королевский Тракт',
      subtitle: 'Прошедшее время, модальные глаголы',
      icon: '🌲',
      badge: 'Элементарный',
      totalLessons: 6
    },
    {
      id: 'B1',
      code: 'B1',
      name: 'Каменная Цитадель',
      subtitle: 'Сложные времена, согласование, дебаты',
      icon: '🏰',
      badge: 'Средний',
      totalLessons: 6
    },
    {
      id: 'B2',
      code: 'B2',
      name: 'Башня Архимага',
      subtitle: 'Идиомы, пассивный залог, публицистика',
      icon: '🔮',
      badge: 'Выше среднего',
      totalLessons: 5
    },
    {
      id: 'C1',
      code: 'C1',
      name: 'Драконий Пик',
      subtitle: 'Академический английский, тонкости стилистики',
      icon: '🐉',
      badge: 'Продвинутый',
      totalLessons: 5
    }
  ]

  // ── Резервные эталонные данные (Offline / Fallback Seeds) ─────────────
  const fallbackData = {
    A1: [
      {
        id: 101,
        title: 'Знакомство и Приветствия',
        description: 'Освоение базовых этикетных фраз диалога, приветствий и личных местоимений.',
        level: 'A1',
        order_index: 1,
        node_type: 'lesson',
        status: 'completed',
        xp: 100,
        score: 100,
        mistakes: 0
      },
      {
        id: 102,
        title: 'Заказ эля и провианта',
        description: 'Речевые формулы вежливой просьбы Would you like и I would like в таверне.',
        level: 'A1',
        order_index: 2,
        node_type: 'lesson',
        status: 'completed',
        xp: 100,
        score: 95,
        mistakes: 1
      },
      {
        id: 103,
        title: 'Глагол To Be в настоящем времени',
        description: 'Формы am, is, are, порядок слов в утверждениях, отрицаниях и общих вопросах.',
        level: 'A1',
        order_index: 3,
        node_type: 'lesson',
        status: 'unlocked', // Текущий активный урок
        xp: 120,
        score: 0,
        mistakes: 0
      },
      {
        id: 104,
        title: 'Present Simple: Распорядок дня',
        description: 'Окончания -s/-es третьего лица, наречия частотности always, often, never.',
        level: 'A1',
        order_index: 4,
        node_type: 'lesson',
        status: 'locked',
        xp: 100,
        score: 0,
        mistakes: 0
      },
      {
        id: 105,
        title: 'Числительные и Торговля',
        description: 'Количественные числительные, цены артефактов и переговоры с купцами.',
        level: 'A1',
        order_index: 5,
        node_type: 'comic_node',
        status: 'locked',
        xp: 150,
        score: 0,
        mistakes: 0
      },
      {
        id: 110,
        title: 'Финальный Босс: Хитрый Гоблин',
        description: 'Комплексное испытание на скорость и точность по всей грамматической базе A1.',
        level: 'A1',
        order_index: 6,
        node_type: 'boss_node',
        status: 'locked',
        xp: 250,
        score: 0,
        mistakes: 0
      }
    ],
    A2: [
      {
        id: 201,
        title: 'Дорожные указатели и Past Simple',
        description: 'Правильные и неправильные глаголы в прошедшем простом времени.',
        level: 'A2',
        order_index: 1,
        node_type: 'lesson',
        status: 'unlocked',
        xp: 120,
        score: 0,
        mistakes: 0
      },
      {
        id: 202,
        title: 'Модальные глаголы: Can, Must, Should',
        description: 'Правила королевского кодекса, запреты и рекомендации на тракте.',
        level: 'A2',
        order_index: 2,
        node_type: 'lesson',
        status: 'locked',
        xp: 120,
        score: 0,
        mistakes: 0
      },
      {
        id: 203,
        title: 'Сравнение существ (Comparative Degree)',
        description: 'Сравнительные и превосходные степени прилагательных (taller, the most powerful).',
        level: 'A2',
        order_index: 3,
        node_type: 'lesson',
        status: 'locked',
        xp: 130,
        score: 0,
        mistakes: 0
      },
      {
        id: 204,
        title: 'Босс Тракта: Лесной Разбойник',
        description: 'Интерактивный поединок на правильный выбор форм прошедшего времени.',
        level: 'A2',
        order_index: 4,
        node_type: 'boss_node',
        status: 'locked',
        xp: 300,
        score: 0,
        mistakes: 0
      }
    ],
    B1: [
      {
        id: 301,
        title: 'Present Perfect: Опыт героя',
        description: 'Различие Present Perfect и Past Simple, маркеры времени ever, never, already.',
        level: 'B1',
        order_index: 1,
        node_type: 'lesson',
        status: 'unlocked',
        xp: 150,
        score: 0,
        mistakes: 0
      },
      {
        id: 302,
        title: 'Условные предложения первого и второго типа',
        description: 'Построение гипотетических конструкций If I were a knight, I would protect the citadel.',
        level: 'B1',
        order_index: 2,
        node_type: 'lesson',
        status: 'locked',
        xp: 160,
        score: 0,
        mistakes: 0
      },
      {
        id: 303,
        title: 'Босс Цитадели: Каменный Страж',
        description: 'Страж требует идеального знания косвенной речи и условных предложений.',
        level: 'B1',
        order_index: 3,
        node_type: 'boss_node',
        status: 'locked',
        xp: 350,
        score: 0,
        mistakes: 0
      }
    ]
  }

  // ── Вычисляемые свойства (Getters) ───────────────────────────────────
  const currentLevelMeta = computed(() => {
    return levels.find(l => l.id === activeLevel.value) || levels[0]
  })

  const completedCount = computed(() => {
    return roadmapTree.value.filter(item => item.status === 'completed').length
  })

  const totalCount = computed(() => {
    return roadmapTree.value.length || currentLevelMeta.value.totalLessons
  })

  const progressPercent = computed(() => {
    if (!totalCount.value) return 0
    return Math.min(100, Math.round((completedCount.value / totalCount.value) * 100))
  })

  const earnedXp = computed(() => {
    return roadmapTree.value
      .filter(item => item.status === 'completed')
      .reduce((sum, item) => sum + (item.xp || 100), 0)
  })

  const nextActiveLesson = computed(() => {
    return roadmapTree.value.find(item => item.status === 'unlocked') || roadmapTree.value[0] || null
  })

  // ── Действия (Actions) ───────────────────────────────────────────────
  /**
   * Получение дорожки тем с бэкенда FastAPI (/api/lessons/tree).
   * При сетевых неполадках или отсутствии связи плавно использует данные сидинга.
   */
  async function fetchRoadmap(level = null) {
    const targetLevel = (level || activeLevel.value).toUpperCase()
    activeLevel.value = targetLevel
    isLoading.value = true
    error.value = null

    try {
      const response = await apiClient.get('/api/lessons/tree', {
        params: { level: targetLevel }
      })

      if (response.data && Array.isArray(response.data) && response.data.length > 0) {
        roadmapTree.value = response.data
      } else {
        // Если база пуста для данного уровня, берем эталонный сид
        roadmapTree.value = fallbackData[targetLevel] || fallbackData.A1
      }
    } catch (err) {
      console.warn(`[RoadmapStore] Серверный запрос /api/lessons/tree (${targetLevel}) недоступен, загружен fallback:`, err.message)
      roadmapTree.value = fallbackData[targetLevel] || fallbackData.A1
      error.value = err.message
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Смена активного уровня сложности (A1, A2, B1 и т.д.)
   */
  async function setLevel(levelId) {
    if (activeLevel.value === levelId) return
    await fetchRoadmap(levelId)
  }

  /**
   * Обработка нажатия на узел дорожки тем.
   * Если урок заблокирован — открывается модальное окно подсказки с защитой от перехода.
   * Если урок доступен (unlocked или completed) — инициируется сессия обучения.
   */
  function handleNodeClick(node) {
    if (node.status === 'locked') {
      lockedLesson.value = node
      showLockedModal.value = true
    } else {
      selectedLesson.value = node
      showLessonSession.value = true
    }
  }

  function closeLockedModal() {
    showLockedModal.value = false
    lockedLesson.value = null
  }

  function closeLessonSession() {
    showLessonSession.value = false
    selectedLesson.value = null
  }

  return {
    // Состояние
    activeLevel,
    roadmapTree,
    isLoading,
    error,
    levels,
    showLockedModal,
    lockedLesson,
    selectedLesson,
    showLessonSession,

    // Геттеры
    currentLevelMeta,
    completedCount,
    totalCount,
    progressPercent,
    earnedXp,
    nextActiveLesson,

    // Действия
    fetchRoadmap,
    setLevel,
    handleNodeClick,
    closeLockedModal,
    closeLessonSession
  }
})

export default useRoadmapStore
