import axios from 'axios';
import { API_URL } from '../api/config';

export async function getPerfil() {
  const response = await axios.get(`${API_URL}/profile`);
  return response.data;
}
/**
 * Fetch profile reviews with optional pagination and ordering.
 * @param {Object} options - { page = 1, limit = 25, order = 'desc' }
 */
export async function getReviews ({ page = 1, limit = 25, order = 'desc' } = {}) {
  const response = await axios.get(`${API_URL}/profile/reviews`, {
    params: {
      pagina: page,
      por_pagina: limit,
      // si quieres ordenar por campo distinto a la fecha, añade 'orden'
      direccion: order // 'asc' o 'desc'
    }
  });
  return response.data;
}

export async function getFavorites ({ page = 1, limit = 25, order = 'desc' } = {}) {
  const response = await axios.get(`${API_URL}/profile/favorites`, {
    params: {
      pagina: page,
      por_pagina: limit,
      direccion: order
    }
  });
  return response.data;
}