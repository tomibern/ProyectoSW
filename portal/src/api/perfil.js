import axios from 'axios';
import { API_URL } from '../api/config';

export async function getPerfil() {
  const token = localStorage.getItem('access_token');
  const res = await axios.get(`${API_URL}/auth/me`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  return res.data;
}
/**
 * Fetch profile reviews with optional pagination and ordering.
 * @param {Object} options - { page = 1, limit = 25, order = 'desc' }
 */
export async function getReviews ({ page = 1, limit = 25, order = 'desc' } = {}) {
  const token = localStorage.getItem('access_token');
  const response = await axios.get(`${API_URL}/profile/reviews`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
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
  const token = localStorage.getItem('access_token');
  const response = await axios.get(`${API_URL}/profile/favorites`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
    params: {
      pagina: page,
      por_pagina: limit,
      direccion: order
    }
  });
  return response.data;
}