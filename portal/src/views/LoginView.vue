<template>
  <div class="login-container">
    <div class="login-card">
      <h1>Iniciar Sesión</h1>
      <p class="subtitle">Accede a tu cuenta con Google</p>
      
      <button @click="loginWithGoogle" class="google-btn">
        <svg width="18" height="18" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
          <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
          <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
          <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
          <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
          <path fill="none" d="M0 0h48v48H0z"/>
        </svg>
        Continuar con Google
      </button>

      <p v-if="error" class="error-message">{{ error }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const error = ref('')

// Determinar la URL base según el entorno
const getApiUrl = () => {
  if (import.meta.env.PROD) {
    return 'https://admin-grupo42.proyecto2025.linti.unlp.edu.ar'
  }
  return 'http://localhost:5000'
}

const API_URL = getApiUrl()

onMounted(() => {
  // Verificar si hay un error en la URL (query string)
  const params = new URLSearchParams(window.location.search)
  const errorParam = params.get('error')
  
  if (errorParam) {
    const errorMessages = {
      'config_error': 'Error de configuración. Por favor, contacta al administrador.',
      'auth_failed': 'Error en la autenticación. Por favor, intenta de nuevo.',
      'invalid_state': 'Sesión inválida. Por favor, intenta de nuevo.',
    }
    error.value = errorMessages[errorParam] || 'Error desconocido'
  }
})

const loginWithGoogle = () => {
  // Redirigir directamente a la API de Flask para iniciar OAuth
  // La API manejará todo el callback y redirigirá de vuelta al frontend con los tokens
  window.location.href = `${API_URL}/api/auth/google/login`
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.login-card {
  background: white;
  border-radius: 16px;
  padding: 60px 40px;
  width: 100%;
  max-width: 420px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

h1 {
  margin: 0 0 8px 0;
  font-size: 28px;
  color: #1a1a1a;
  text-align: center;
}

.subtitle {
  margin: 0 0 40px 0;
  color: #666;
  text-align: center;
  font-size: 15px;
}

.google-btn {
  width: 100%;
  padding: 16px 24px;
  background: white;
  border: 2px solid #ddd;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  transition: all 0.3s ease;
  color: #444;
}

.google-btn:hover {
  border-color: #4285F4;
  box-shadow: 0 4px 16px rgba(66, 133, 244, 0.3);
  transform: translateY(-2px);
}

.error-message {
  margin-top: 24px;
  padding: 12px;
  background: #fee;
  color: #c33;
  border-radius: 8px;
  font-size: 14px;
  text-align: center;
}
</style>
