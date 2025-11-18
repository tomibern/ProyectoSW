import axios from 'axios';
import { API_URL } from '../api/config';
import { useToken } from '@/composables/useToken';
import { data } from 'autoprefixer';

const { getAccessToken } = useToken();

export async function getPerfil() {
  const token = getAccessToken();
  
  if (!token) {
    throw new Error('No access token found');
  }
  
  const res = await axios.get(`${API_URL}/auth/me`, {
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
  });
  return res.data;
}
/**
 * Fetch profile reviews with optional pagination and ordering.
 * @param {Object} options - { page = 1, limit = 25, orden = 'fecha_creacion', direccion = 'desc' }
 */
export async function getReviews ({ page = 1, limit = 25, orden = 'fecha_creacion', direccion = 'desc' } = {}) {
  const token = getAccessToken();
  
  if (!token) {
    throw new Error('No access token found');
  }
  
  try {
    const response = await axios.get(`${API_URL}/profile/reviews`, {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      params: {
        pagina: page,
        por_pagina: limit,
        orden: orden,
        direccion: direccion
      }
    });
    console.log('Reviews API response:', data);
    return response.data;
  } catch (error) {
    console.error('getReviews error:', error.response?.status, error.response?.data);
    throw error;
  }
}

export async function getFavorites ({ page = 1, limit = 25, orden = 'fecha_creacion', direccion = 'desc' } = {}) {
  const token = getAccessToken();
  
  if (!token) {
    throw new Error('No access token found');
  }
  
  const response = await axios.get(`${API_URL}/profile/favorites`, {
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    params: {
      pagina: page,
      por_pagina: limit,
      orden: orden,
      direccion: direccion
    }
  });
  return response.data;
}