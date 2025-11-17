<template>
  <div class="callback-container">
    <div class="callback-card">
      <div v-if="loading" class="loading">
        <div class="spinner"></div>
        <p>Procesando autenticación...</p>
      </div>
      
      <div v-else-if="error" class="error">
        <svg width="64" height="64" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="12" cy="12" r="10" stroke="#ef4444" stroke-width="2"/>
          <path d="M15 9L9 15M9 9L15 15" stroke="#ef4444" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <h2>Error de autenticación</h2>
        <p>{{ error }}</p>
        <button @click="goToLogin" class="retry-btn">Volver a intentar</button>
      </div>
      
      <div v-else class="success">
        <svg width="64" height="64" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="12" cy="12" r="10" stroke="#22c55e" stroke-width="2"/>
          <path d="M8 12L11 15L16 9" stroke="#22c55e" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <h2>¡Autenticación exitosa!</h2>
        <p>Redirigiendo...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(true)
const error = ref('')

onMounted(() => {
  processOAuthCallback()
})

const processOAuthCallback = () => {
  try {
    // Los tokens vienen en la query string (no en el hash)
    const params = new URLSearchParams(window.location.search)
    console.log('URL completa:', window.location.href)
    console.log('Search params:', window.location.search)
    console.log('Params:', Object.fromEntries(params))
    
    const accessToken = params.get('access_token')
    const refreshToken = params.get('refresh_token')
    const errorParam = params.get('error')
    
    console.log('Access Token:', accessToken)
    console.log('Refresh Token:', refreshToken)
    
    if (errorParam) {
      throw new Error(`Error de OAuth: ${errorParam}`)
    }
    
    if (!accessToken || !refreshToken) {
      throw new Error('No se recibieron los tokens de autenticación')
    }
    
    // Guardar tokens en localStorage
    localStorage.setItem('access_token', accessToken)
    localStorage.setItem('refresh_token', refreshToken)
    
    console.log('Tokens guardados en localStorage')
    console.log('Access token en localStorage:', localStorage.getItem('access_token'))
    
    // Obtener información del usuario
    fetchUserInfo(accessToken)
    
  } catch (err) {
    console.error('Error en processOAuthCallback:', err)
    error.value = err.message
    loading.value = false
  }
}

const fetchUserInfo = async (token) => {
  try {
    // Determinar la URL base según el entorno
    const API_URL = import.meta.env.PROD 
      ? 'https://admin-grupo42.proyecto2025.linti.unlp.edu.ar'
      : 'http://localhost:5000'
    
    console.log('Fetching user info from:', `${API_URL}/api/auth/me`)
    console.log('Using token:', token.substring(0, 20) + '...')
    
    const response = await fetch(`${API_URL}/api/auth/me`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    console.log('Response status:', response.status)
    
    if (!response.ok) {
      const errorData = await response.json()
      console.error('Error response:', errorData)
      throw new Error('Error al obtener información del usuario')
    }
    
    const userData = await response.json()
    console.log('User data:', userData)
    
    // Guardar información del usuario
    localStorage.setItem('user_id', userData.id)
    localStorage.setItem('user_email', userData.email)
    localStorage.setItem('user_alias', userData.alias)
    
    console.log('User data guardada en localStorage')
    
    loading.value = false
    
    // Redirigir al home después de 1 segundo
    setTimeout(() => {
      router.push('/')
    }, 1000)
    
  } catch (err) {
    console.error('Error en fetchUserInfo:', err)
    error.value = err.message
    loading.value = false
  }
}

const goToLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.callback-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.callback-card {
  background: white;
  border-radius: 16px;
  padding: 60px 40px;
  width: 100%;
  max-width: 420px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  text-align: center;
}

.loading,
.error,
.success {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.spinner {
  width: 48px;
  height: 48px;
  border: 4px solid #e0e0e0;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

h2 {
  margin: 0;
  font-size: 24px;
  color: #1a1a1a;
}

p {
  margin: 0;
  color: #666;
  font-size: 15px;
}

.retry-btn {
  margin-top: 12px;
  padding: 12px 32px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.retry-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}
</style>
