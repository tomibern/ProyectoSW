// portal/src/api/sitios.js
import axios from "axios";
import { API_URL } from "../config";


export async function getSitios() {
  const response = await axios.get(`${API_URL}/sites`);
  return response.data;
}

export async function getSitioPorId(id) {
  const response = await axios.get(`${API_URL}/sites/${id}`);
  return response.data;
}

export async function getMasRecientes(){
  const response = await axios.get(`${API_URL}/sites/recent`);
  return response.data;
}

export async function getTopRated(limit = 5) {
  const response = await axios.get(`${API_URL}/sites/top`, {
    params: { limit }
  });
  return response.data;
}

export async function agregar_favorito(id) {
  const token = localStorage.getItem('access_token')
  const headers = token ? { Authorization: `Bearer ${token}` } : {}
  const response = await axios.post(`${API_URL}/sites/${id}/favorite`, {}, { headers })
  return response.data
}

export async function quitar_favorito(id) {
  const token = localStorage.getItem('access_token')
  const headers = token ? { Authorization: `Bearer ${token}` } : {}
  const response = await axios.delete(`${API_URL}/sites/${id}/favorite`, { headers })
  return response.data
}

export async function isFavorito(id) {
  const token = localStorage.getItem('access_token')
  const headers = token ? { Authorization: `Bearer ${token}` } : {}
  const response = await axios.get(`${API_URL}/sites/${id}/is_favorite`, { headers })
  return response.data.is_favorite
}

export async function getReviewsDeSitio(id, pagina = 1, por_pagina = 5) {
  const response = await axios.get(
    `${API_URL}/sites/${id}/reviews`,
    {
      params: {
        pagina,
        por_pagina
      }
    }
  )
  return response.data
}

export async function crearResena(sitioId, data) {
  const token = localStorage.getItem('access_token')
  
  if (!token) {
    throw new Error('No access token found')
  }
  
  const response = await axios.post(
    `${API_URL}/sites/${sitioId}/reviews`,
    data,
    {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    }
  )
  return response.data
}

export async function eliminarResena(resenaId) {
  const token = localStorage.getItem('access_token')
  
  if (!token) {
    throw new Error('No access token found')
  }
  
  const response = await axios.delete(
    `${API_URL}/reviews/${resenaId}`,
    {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    }
  )
  return response.data
}

export async function getImagenesDeSitio(id) {
  const response = await axios.get(`${API_URL}/sites/${id}/images`);
  return response.data;
}

// función para búsqueda y filtros
export async function searchSitios(params = {}) {
  const response = await axios.get(`${API_URL}/sites/search`, { params })
  return response.data
}

// función para obtener opciones de filtros
export async function getFiltros() {
  const response = await axios.get(`${API_URL}/sites/filtros`)
  return response.data
}

// función para búsqueda por cercanía geográfica
export async function searchNearby(params = {}) {
  const response = await axios.get(`${API_URL}/sites/nearby`, { params })
  return response.data
}

// Export default for consumers that import the module as a default.

export async function getFavoritos() {
  const token = localStorage.getItem('access_token');
  
  if (!token) {
    throw new Error('No access token found');
  }
  
  const response = await axios.get(`${API_URL}/sites/favorites`, 
    {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
    });
  return response.data;
}

// Export default for consumers that import the module as a default.
export default {
  getSitios,
  getSitioPorId,
  getMasRecientes,
  getTopRated,
  agregar_favorito,
  quitar_favorito,
  isFavorito,
  getReviewsDeSitio,
  crearResena,
  getFavoritos,
  getImagenesDeSitio
}
