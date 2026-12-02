import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

const LOCATION_KEY = 'engtruck_tavern_location'

export const TAVERN_LOCATIONS = [
  {
    id: 'indoor',
    label: 'Зал таверны',
    hint: 'Камин, люстры и тёплый свет',
    icon: '🏰',
    src: '/assets/locations/tavern_indoor.jpg',
    accent: '#fbbf24',
    accentSoft: '#ffd970'
  },
  {
    id: 'festival',
    label: 'Фестиваль фонарей',
    hint: 'Ночь, фонарики и магия',
    icon: '🏮',
    src: '/assets/locations/tavern_festival.jpg',
    accent: '#5eead4',
    accentSoft: '#c4b5fd'
  }
]

function readSavedLocation() {
  if (typeof window === 'undefined') return 'indoor'
  try {
    const saved = window.localStorage.getItem(LOCATION_KEY)
    return TAVERN_LOCATIONS.some((loc) => loc.id === saved) ? saved : 'indoor'
  } catch (e) {
    return 'indoor'
  }
}

/**
 * Глобальное состояние интерфейса (UI Store).
 * Нужно, чтобы главный экран мог открыть мобильную шторку навигации,
 * хотя сама шторка живёт в AppLayout: на главной странице стандартная
 * шапка скрыта, и точка входа в меню перенесена в блок аккаунта.
 *
 * Здесь же хранится выбранная локация таверны: она общая для главной
 * сцены и верхней панели, поэтому переключатель и фон всегда синхронны.
 */
export const useUiStore = defineStore('ui', () => {
  const isDrawerOpen = ref(false)
  const tavernLocation = ref(readSavedLocation())

  const currentTavern = computed(
    () => TAVERN_LOCATIONS.find((loc) => loc.id === tavernLocation.value) || TAVERN_LOCATIONS[0]
  )
  const isFestival = computed(() => tavernLocation.value === 'festival')

  function openDrawer() {
    isDrawerOpen.value = true
  }

  function closeDrawer() {
    isDrawerOpen.value = false
  }

  function toggleDrawer() {
    isDrawerOpen.value = !isDrawerOpen.value
  }

  function setTavernLocation(locationId) {
    if (!TAVERN_LOCATIONS.some((loc) => loc.id === locationId)) return
    tavernLocation.value = locationId
    try {
      window.localStorage.setItem(LOCATION_KEY, locationId)
    } catch (e) {
      /* приватный режим может запрещать localStorage */
    }
  }

  function toggleTavernLocation() {
    setTavernLocation(tavernLocation.value === 'indoor' ? 'festival' : 'indoor')
  }

  return {
    isDrawerOpen,
    openDrawer,
    closeDrawer,
    toggleDrawer,
    tavernLocation,
    tavernLocations: TAVERN_LOCATIONS,
    currentTavern,
    isFestival,
    setTavernLocation,
    toggleTavernLocation
  }
})

export default useUiStore
