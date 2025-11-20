import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import MapView from '../views/MapView.vue'
import LoginView from '../views/LoginView.vue'
import AuthCallbackView from '../views/AuthCallbackView.vue'
import SiteDetailView from '@/views/SiteDetailView.vue'
import ProfileView from '@/views/ProfileView.vue'
import SitiosView from '@/views/SitiosView.vue'

// Función para verificar autenticación
const isAuthenticated = () => {
  const token = localStorage.getItem('access_token')
  if (!token) return false
  
  // Opcional: verificar si el token está expirado
  try {
    // Decodificar JWT (simple check, no validación de firma)
    const payload = JSON.parse(atob(token.split('.')[1]))
    const exp = payload.exp * 1000 // Convertir a milisegundos
    
    if (Date.now() >= exp) {
      // Token expirado, limpiar
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      return false
    }
    
    return true
  } catch (error) {
    // Si hay error al decodificar, asumir que el token es válido
    // (puede ser un token opaco o formato diferente)
    return true
  }
}

// Guard para rutas protegidas
const requireAuth = (to, from, next) => {
  if (isAuthenticated()) {
    next()
  } else {
    // Redirigir al home si no está autenticado
    next({ name: 'home' })
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/sitios',
      name: 'sitios-listado',
      component: SitiosView,
    },
    {path: '/mapa',
      name: 'mapa',
      component: MapView,
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/auth/callback',
      name: 'auth-callback',
      component: AuthCallbackView,
    },
    {
      path: '/sitios/:id',
      name: 'sitios',
      component: SiteDetailView,
    },
    {
      path: '/perfil',
      name: 'perfil',
      component: ProfileView,
      beforeEnter: requireAuth,
      meta: { requiresAuth: true }
    },
    {
      path: "/ver-todos",
      name: "show-all",
      component: () => import("@/views/VerTodos.vue")
    }

  ],
})

// Guard global - verifica autenticación antes de cada navegación
router.beforeEach((to, from, next) => {
  const requiresAuth = to.meta.requiresAuth
  const authenticated = isAuthenticated()

  if (requiresAuth && !authenticated) {
    // Si la ruta requiere autenticación y no está autenticado
    console.warn('Access denied: Authentication required for', to.path)
    
    // Mostrar mensaje opcional (puedes comentarlo si no quieres el alert)
    if (from.name !== 'home') {
      // Solo mostrar si no venimos del home para evitar alerts repetidos
      alert('Debes iniciar sesión para acceder a esta página')
    }
    
    next({ name: 'home' })
  } else {
    // Permitir navegación
    next()
  }
})

export default router
