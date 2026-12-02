import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import apiClient from '../api/axios'

/**
 * Единое хранилище дорожки обучения (Single Source of Truth = Backend API + SQLite).
 * Поддерживает все 6 уровней CEFR: A1, A2, B1, B2, C1, C2.
 */
export const useRoadmapStore = defineStore('roadmap', () => {
  const activeLevel = ref('A1')
  const roadmapTree = ref([])
  const isLoading = ref(false)
  const error = ref(null)

  const showLockedModal = ref(false)
  const lockedLesson = ref(null)

  const selectedLesson = ref(null)
  const showLessonSession = ref(false)

  const levels = ref([
    {
      id: 'A1',
      code: 'A1',
      name: 'Таверна Новичков',
      subtitle: 'Приветствия, to be, быт, предлоги и планы',
      icon: '🍺',
      badge: 'Начальный',
      totalLessons: 0,
      completedLessons: 0,
      progressPercent: 0,
      xpReward: 0
    },
    {
      id: 'A2',
      code: 'A2',
      name: 'Королевский Тракт',
      subtitle: 'Past Simple, сравнения, модальные и планы',
      icon: '🌲',
      badge: 'Элементарный',
      totalLessons: 0,
      completedLessons: 0,
      progressPercent: 0,
      xpReward: 0
    },
    {
      id: 'B1',
      code: 'B1',
      name: 'Каменная Цитадель',
      subtitle: 'Conditionals, пассив, фразовые глаголы',
      icon: '🏰',
      badge: 'Средний',
      totalLessons: 0,
      completedLessons: 0,
      progressPercent: 0,
      xpReward: 0
    },
    {
      id: 'B2',
      code: 'B2',
      name: 'Башня Архимага',
      subtitle: 'Mixed Conditionals, инверсия, деловой стиль',
      icon: '🔮',
      badge: 'Выше среднего',
      totalLessons: 0,
      completedLessons: 0,
      progressPercent: 0,
      xpReward: 0
    },
    {
      id: 'C1',
      code: 'C1',
      name: 'Драконий Пик',
      subtitle: 'Cleft, Subjunctive, коллокации и риторика',
      icon: '🐉',
      badge: 'Продвинутый',
      totalLessons: 0,
      completedLessons: 0,
      progressPercent: 0,
      xpReward: 0
    },
    {
      id: 'C2',
      code: 'C2',
      name: 'Трон Древних',
      subtitle: 'Стилистика, редкие идиомы, анализ подтекста',
      icon: '👑',
      badge: 'Мастерство',
      totalLessons: 0,
      completedLessons: 0,
      progressPercent: 0,
      xpReward: 0
    }
  ])

  const currentLevelMeta = computed(() => {
    return levels.value.find(l => l.id === activeLevel.value) || levels.value[0]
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
      .reduce((sum, item) => sum + (item.earned_xp || item.xp_reward || item.xp || 100), 0)
  })

  const nextActiveLesson = computed(() => {
    return roadmapTree.value.find(item => item.status === 'unlocked') || roadmapTree.value[0] || null
  })

  /**
   * Загрузка дерева уроков исключительно с REST API FastAPI (/api/lessons/tree).
   * Любые правки преподавателя мгновенно отражаются у всех учеников.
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

      if (Array.isArray(response.data)) {
        roadmapTree.value = response.data
        const targetLvlObj = levels.value.find(l => l.id === targetLevel)
        if (targetLvlObj && response.data.length > 0) {
          targetLvlObj.totalLessons = response.data.length
          targetLvlObj.completedLessons = response.data.filter(i => i.status === 'completed').length
          targetLvlObj.progressPercent = Math.min(100, Math.round((targetLvlObj.completedLessons / targetLvlObj.totalLessons) * 100))
          targetLvlObj.xpReward = response.data.reduce((s, i) => s + Number(i.xp_reward || i.xp || 100), 0)
        }
      } else {
        roadmapTree.value = []
      }
    } catch (err) {
      console.error(`[RoadmapStore] Ошибка загрузки /api/lessons/tree (${targetLevel}):`, err.message)
      roadmapTree.value = []
      error.value = err.response?.data?.detail || err.message || 'Не удалось загрузить курсы с сервера FastAPI'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchLevelSummaries() {
    try {
      const { data } = await apiClient.get('/api/levels/summary')
      if (Array.isArray(data)) {
        for (const item of data) {
          const target = levels.value.find(l => l.id === item.code)
          if (target) {
            target.totalLessons = Number(item.total_lessons ?? target.totalLessons)
            target.completedLessons = Number(item.completed_lessons ?? 0)
            target.progressPercent = Number(item.progress_percent ?? 0)
            target.xpReward = Number(item.total_xp ?? target.xpReward)
          }
        }
      }
    } catch (err) {
      console.warn('[RoadmapStore] Не удалось загрузить сводку колод:', err?.message || err)
    }
  }

  async function setLevel(levelId) {
    if (activeLevel.value === levelId && roadmapTree.value.length > 0) return
    await fetchRoadmap(levelId)
  }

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
    activeLevel,
    roadmapTree,
    isLoading,
    error,
    levels,
    showLockedModal,
    lockedLesson,
    selectedLesson,
    showLessonSession,
    currentLevelMeta,
    completedCount,
    totalCount,
    progressPercent,
    earnedXp,
    nextActiveLesson,
    fetchRoadmap,
    fetchLevelSummaries,
    setLevel,
    handleNodeClick,
    closeLockedModal,
    closeLessonSession
  }
})

export default useRoadmapStore
