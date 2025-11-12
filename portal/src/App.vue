<template>
  <div class="min-h-screen flex flex-col bg-gray-50 text-gray-800">
    <!-- Header -->
    <header class="main-header bg-white shadow-md">
        <h1 @click="goToHome" class="text-2xl font-bold text-blue-700 logo-title">Portal de Sitios</h1>
        <nav class="header-nav space-x-6 text-gray-600 flex items-center">
          <RouterLink
            to="/about"
            class="hover:text-blue-700 transition-colors"
            active-class="font-semibold text-blue-700"
            >Acerca de</RouterLink
          >
          <RouterLink
            to="/map"
            class="hover:text-blue-700 transition-colors"
            active-class="font-semibold text-blue-700"
            >Mapa</RouterLink
          >
          <RouterLink
            to="/sitios"
            class="hover:text-blue-700 transition-colors"
            active-class="font-semibold text-blue-700"
            >Sitios Historicos</RouterLink
          >
        </nav>
        
        <!-- Botón de autenticación -->
        <button 
          v-if="!isAuthenticated"
          @click="goToLogin"
          class="btn-login-header"
        >
          Iniciar sesión
        </button>
        <button 
          v-else
          @click="handleLogout"
          class="btn-logout-header"
        >
          Cerrar sesión
        </button>
    </header>

    <!-- Main content -->
    <main class="flex-1 max-w-6xl mx-auto px-4 py-8">
      <RouterView />
    </main>

    <!-- Footer -->
    <footer class="bg-gray-100 border-t text-center py-4 text-sm text-gray-500">
      © 2025 Portal de Sitios
    </footer>
  </div>
</template>

<script setup>
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'

const router = useRouter()
const { isAuthenticated, logout } = useAuth()

const goToHome = () => {
  router.push('/')
}

const goToLogin = () => {
  router.push('/login')
}

const handleLogout = () => {
  logout()
}
</script>

<style scoped>

.main-header{
  display: flex;
  align-items: center;
  padding-top: 10px;
  justify-content: space-between;
}

.logo-title {
  cursor: pointer;
  transition: all 0.2s ease;
}

.logo-title:hover {
  opacity: 0.8;
  transform: scale(1.02);
}

.header-nav{
  display: flex;
  gap: 10px;
}
.btn-login-header {
  padding: 8px 20px;
  background: #4f46e5;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
  justify-self: flex-end;
}

.btn-login-header:hover {
  background: #4338ca;
  transform: translateY(-1px);
}

.btn-logout-header {
  padding: 8px 20px;
  background: #ef4444;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.btn-logout-header:hover {
  background: #dc2626;
  transform: translateY(-1px);
}
</style>

