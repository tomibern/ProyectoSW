import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useToken } from './useToken'

// Determinar la URL base según el entorno
const getApiUrl = () => {
  if (import.meta.env.PROD) {
    return 'https://admin-grupo42.proyecto2025.linti.unlp.edu.ar'
  }
  return 'http://localhost:5000'
}

const API_URL = getApiUrl()

export function useAuth() {
  const router = useRouter()
  const { accessToken, refreshToken, setTokens, clearTokens, getAccessToken, getRefreshToken } = useToken()

  const isAuthenticated = computed(() => !!accessToken.value)

  const logout = () => {
    clearTokens()
    router.push('/login')
  }

  const refreshAccessToken = async () => {
    try {
      const currentRefreshToken = getRefreshToken()
      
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
      setTokens(data.access_token, currentRefreshToken)

      return data.access_token
    } catch (error) {
      // Si falla el refresh, hacer logout
      logout()
      throw error
    }
  }

  const fetchWithAuth = async (url, options = {}) => {
    const currentToken = getAccessToken()
    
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
    
    // Métodos
    setTokens,
    logout,
    refreshAccessToken,
    fetchWithAuth,
    getCurrentUser,
  }
}
