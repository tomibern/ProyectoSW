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
        
        <!-- Botón de autenticación / menú de usuario -->
        <div class="auth-area">
          <button
            v-if="!isAuthenticated"
            @click="goToLogin"
            class="btn-login-header"
          >
            Iniciar sesión
          </button>

          <div v-else class="user-menu">
            <button type="button" class="user-toggle" @click.stop="showMenu = !showMenu" aria-haspopup="true" :aria-expanded="showMenu">
              Cuenta
              <span class="caret">▾</span>
            </button>
            <div v-if="showMenu" class="user-dropdown" role="menu">
              <button class="dropdown-item" @click="goToProfile">Ver perfil</button>
              <button class="dropdown-item" @click="handleLogout">Cerrar sesión</button>
            </div>
          </div>
        </div>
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

import { ref, onMounted } from 'vue'

const showMenu = ref(false)

const goToHome = () => {
  router.push('/')
}

const goToLogin = () => {
  router.push('/login')
}

const goToProfile = () => {
  showMenu.value = false
  router.push('/perfil')
}

const handleLogout = async () => {
  showMenu.value = false
  await logout()
  router.push('/')
}

// small directive replacement for click.outside used in template
onMounted(() => {
  document.addEventListener('click', (e) => {
    const menu = document.querySelector('.user-menu')
    if (!menu) return
    if (!menu.contains(e.target)) showMenu.value = false
  })
})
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

.auth-area { display:flex; align-items:center; }
.user-menu { position: relative; }
.user-toggle { padding: 8px 12px; border-radius:6px; background:#fff; border:1px solid #ddd; cursor:pointer }
.user-toggle .caret { margin-left:8px }
.user-dropdown { position:absolute; right:0; top:calc(100% + 6px); background:#fff; border:1px solid #ddd; box-shadow:0 4px 10px rgba(0,0,0,0.08); border-radius:6px; min-width:160px; z-index:50 }
.dropdown-item { display:block; width:100%; padding:10px 12px; text-align:left; background:transparent; border:none; cursor:pointer }
.dropdown-item:hover { background:#f3f4f6 }
</style>

