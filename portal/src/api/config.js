// Determinar la URL base según el entorno
const getApiUrl = () => {
  if (import.meta.env.PROD) {
    return 'https://admin-grupo42.proyecto2025.linti.unlp.edu.ar/api'
  }
  return 'http://localhost:5000/api'
}

// URL base
export const API_URL = getApiUrl();