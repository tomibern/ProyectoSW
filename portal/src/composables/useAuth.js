import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

// Determinar la URL base según el entorno
const getApiUrl = () => {
  if (import.meta.env.PROD) {
    return 'https://admin-grupo42.proyecto2025.linti.unlp.edu.ar'
  }
  return 'http://localhost:5000'
}

const API_URL = getApiUrl()

// Estado global de autenticación
const accessToken = ref(localStorage.getItem('access_token'))
const refreshToken = ref(localStorage.getItem('refresh_token'))
const userId = ref(localStorage.getItem('user_id'))
const userEmail = ref(localStorage.getItem('user_email'))

export function useAuth() {
  const router = useRouter()

  const isAuthenticated = computed(() => !!accessToken.value)

  const setTokens = (access, refresh) => {
    accessToken.value = access
    refreshToken.value = refresh
    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
  }

  const setUserData = (data) => {
    userId.value = data.id
    userEmail.value = data.email
    localStorage.setItem('user_id', data.id)
    localStorage.setItem('user_email', data.email)
    localStorage.setItem('user_alias', data.alias)
  }

  const logout = () => {
    accessToken.value = null
    refreshToken.value = null
    userId.value = null
    userEmail.value = null
    localStorage.clear()
    router.push('/login')
  }

  const refreshAccessToken = async () => {
    try {
      const currentRefreshToken = localStorage.getItem('refresh_token')
      
      if (!currentRefreshToken) {
        throw new Error('No refresh token available')
      }
      
      const response = await fetch(`${API_URL}/api/auth/refresh`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          refresh_token: currentRefreshToken,
        }),
      })

      if (!response.ok) {
        throw new Error('Failed to refresh token')
      }

      const data = await response.json()
      accessToken.value = data.access_token
      localStorage.setItem('access_token', data.access_token)

      return data.access_token
    } catch (error) {
      // Si falla el refresh, hacer logout
      logout()
      throw error
    }
  }

  const fetchWithAuth = async (url, options = {}) => {
    // Siempre obtener el token más reciente de localStorage
    const currentToken = localStorage.getItem('access_token')
    
    if (!currentToken) {
      throw new Error('No access token available')
    }
    
    // Agregar el token al header
    const headers = {
      ...options.headers,
      'Authorization': `Bearer ${currentToken}`,
    }

    let response = await fetch(url, {
      ...options,
      headers,
    })

    // Si es 401, intentar refrescar el token
    if (response.status === 401) {
      try {
        const newToken = await refreshAccessToken()
        
        // Reintentar la petición con el nuevo token
        response = await fetch(url, {
          ...options,
          headers: {
            ...options.headers,
            'Authorization': `Bearer ${newToken}`,
          },
        })
      } catch {
        throw new Error('Authentication failed')
      }
    }

    return response
  }

  const getCurrentUser = async () => {
    try {
      const response = await fetchWithAuth(`${API_URL}/api/auth/me`)
      
      if (!response.ok) {
        throw new Error('Failed to get user info')
      }

      const data = await response.json()
      setUserData(data)
      return data
    } catch (error) {
      console.error('Error getting user:', error)
      throw error
    }
  }

  return {
    // Estado
    isAuthenticated,
    accessToken,
    userId,
    userEmail,
    
    // Métodos
    setTokens,
    setUserData,
    logout,
    refreshAccessToken,
    fetchWithAuth,
    getCurrentUser,
  }
}
