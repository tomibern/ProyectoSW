import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import MapView from '../views/MapView.vue'
import LoginView from '../views/LoginView.vue'
import AuthCallbackView from '../views/AuthCallbackView.vue'
import SiteDetailView from '@/views/SiteDetailView.vue'
import ProfileView from '@/views/ProfileView.vue'
import SitiosView from '@/views/SitiosView.vue'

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
    },
    {
      path: "/ver-todos",
      name: "show-all",
      component: () => import("@/views/VerTodos.vue")
    }

  ],
})

export default router
