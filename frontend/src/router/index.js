import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

// Импорт компонентов представлений (Views)
import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import DictionaryView from '../views/DictionaryView.vue'
import VocabularyView from '../views/VocabularyView.vue'
import AchievementsView from '../views/AchievementsView.vue'
import ProfileView from '../views/ProfileView.vue'
import TeacherView from '../views/TeacherView.vue'
import TeacherStudioView from '../views/TeacherStudioView.vue'
import NotFoundView from '../views/NotFoundView.vue'

/**
 * Конфигурация маршрутизации Vue Router 4.
 * Включает декларативную защиту роутов (Navigation Guards):
 * - requiresAuth: доступ только для авторизованных пользователей с валидной сессией.
 * - guestOnly: доступ только для неавторизованных гостей (страницы входа и регистрации).
 * - requiresRole: ролевая дифференциация доступа (RBAC) для кабинета преподавателя.
 */
const routes = [
  {
    path: '/',
    name: 'Home',
    component: HomeView,
    meta: {
      title: 'Карта курсов',
      requiresAuth: true
    }
  },
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
    meta: {
      title: 'Вход в залу',
      guestOnly: true
    }
  },
  {
    path: '/register',
    name: 'Register',
    component: RegisterView,
    meta: {
      title: 'Вступление в Гильдию',
      guestOnly: true
    }
  },
  {
    path: '/dictionary',
    name: 'Dictionary',
    component: VocabularyView,
    meta: {
      title: 'Персональный словарь',
      requiresAuth: true
    }
  },
  {
    path: '/vocabulary',
    name: 'Vocabulary',
    component: VocabularyView,
    meta: {
      title: 'Персональный лексикон',
      requiresAuth: true
    }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: ProfileView,
    meta: {
      title: 'Личный кабинет учащегося',
      requiresAuth: true
    }
  },
  {
    path: '/achievements',
    name: 'Achievements',
    component: AchievementsView,
    meta: {
      title: 'Книга достижений',
      requiresAuth: true
    }
  },
  {
    path: '/teacher',
    name: 'TeacherStudio',
    component: TeacherStudioView,
    meta: {
      title: 'Мастерская наставника (RBAC)',
      requiresAuth: true,
      requiresRole: ['teacher', 'admin']
    }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: NotFoundView,
    meta: {
      title: 'Страница не найдена'
    }
  }
]

export const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  }
})

// ── ГЛОБАЛЬНЫЙ НАВИГАЦИОННЫЙ ГВАРД (NAVIGATION GUARD) ────────────────
router.beforeEach(async (to, from, next) => {
  // Установка динамического заголовка вкладки браузера
  document.title = to.meta.title ? `${to.meta.title} — EngTruck` : 'EngTruck — Интерактивная платформа'

  const authStore = useAuthStore()

  // Если сессия еще не восстановлена из LocalStorage, восстанавливаем
  if (!authStore.user && localStorage.getItem('token')) {
    try {
      await authStore.initAuth()
    } catch (e) {
      console.warn('[NavigationGuard] Ошибка восстановления сессии:', e)
    }
  }

  const isAuth = authStore.isAuthenticated

  // 1. Проверка защищенных маршрутов (requiresAuth)
  if (to.meta.requiresAuth && !isAuth) {
    console.info(`[NavigationGuard] Доступ к ${to.path} отклонен: требуется авторизация. Перенаправление на /login`)
    return next({
      path: '/login',
      query: { redirect: to.fullPath }
    })
  }

  // 2. Проверка маршрутов только для гостей (guestOnly: /login, /register)
  if (to.meta.guestOnly && isAuth) {
    console.info(`[NavigationGuard] Пользователь уже авторизован. Перенаправление с ${to.path} на главную /`)
    return next({ path: '/' })
  }

  // 3. Проверка ролевого доступа RBAC (requiresRole: ['teacher', 'admin'])
  if (to.meta.requiresRole && isAuth) {
    const userRole = authStore.userRole
    const allowedRoles = to.meta.requiresRole

    if (!allowedRoles.includes(userRole)) {
      console.warn(`[NavigationGuard] RBAC Отказ (HTTP 403 Forbidden): роль "${userRole}" не имеет доступа к ${to.path}`)
      window.dispatchEvent(new CustomEvent('auth:forbidden', {
        detail: { message: `Отказ в доступе (HTTP 403 Forbidden). Требуется роль: ${allowedRoles.join('/')}` }
      }))
      return next({ path: '/' })
    }
  }

  next()
})

export default router
