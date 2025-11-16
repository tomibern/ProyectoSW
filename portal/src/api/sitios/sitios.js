// portal/src/api/sitios.js
import axios from "axios";
import { API_URL } from "../config";
import { useToken } from '@/composables/useToken';

const { getAccessToken } = useToken();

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

export async function getFavoritos() {
  const token = getAccessToken();
  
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

export async function agregarFavorito(sitioId) {
  const token = getAccessToken();
  
  if (!token) {
    throw new Error('No access token found');
  }
  
  const response = await axios.post(`${API_URL}/sites/${sitioId}/favorite`, 
    {},
    {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
    });
  return response.data;
}

export async function quitarFavorito(sitioId) {
  const token = getAccessToken();
  
  if (!token) {
    throw new Error('No access token found');
  }
  
  const response = await axios.delete(`${API_URL}/sites/${sitioId}/favorite`, 
    {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
    });
  return response.data;
}

export async function getResenasSitio(sitioId, params = {}) {
  const response = await axios.get(`${API_URL}/sites/${sitioId}/reviews`, {
    params
  });
  return response.data;
}

export async function crearResena(sitioId, data) {
  const token = getAccessToken();
  
  if (!token) {
    throw new Error('No access token found');
  }
  
  const response = await axios.post(`${API_URL}/sites/${sitioId}/reviews`, 
    data,
    {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
    });
  return response.data;
}

