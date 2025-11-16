// portal/src/api/sitios.js
import axios from "axios";
import { API_URL } from "../config";


export async function getSitios() {
  const response = await axios.get(`${API_URL}/sitios`);
  return response.data;
}

export async function getSitioPorId(id) {
  const response = await axios.get(`${API_URL}/sitios/${id}`);
  return response.data;
}

export async function getMasRecientes(){
  const response = await axios.get(`${API_URL}/sitios/recent`);
  return response.data;
}
export async function agregar_favorito(id) {
  const token = localStorage.getItem('access_token')
  const headers = token ? { Authorization: `Bearer ${token}` } : {}
  const response = await axios.post(`${API_URL}/sitios/${id}/favorite`, {}, { headers })
  return response.data
}

export async function quitar_favorito(id) {
  const token = localStorage.getItem('access_token')
  const headers = token ? { Authorization: `Bearer ${token}` } : {}
  const response = await axios.delete(`${API_URL}/sitios/${id}/favorite`, { headers })
  return response.data
}

export async function isFavorito(id) {
  const token = localStorage.getItem('access_token')
  const headers = token ? { Authorization: `Bearer ${token}` } : {}
  const response = await axios.get(`${API_URL}/sitios/${id}/is_favorite`, { headers })
  return response.data.is_favorite
}

export async function getReviewsDeSitio(id, pagina = 1, por_pagina = 5) {
  const response = await axios.get(
    `${API_URL}/sitios/${id}/reviews`,
    {
      params: {
        pagina,
        por_pagina
      }
    }
  )
  return response.data
}

// Export default for consumers that import the module as a default.
export default {
  getSitios,
  getSitioPorId,
  getMasRecientes,
  agregar_favorito,
  quitar_favorito,
  isFavorito,
  getReviewsDeSitio
}
