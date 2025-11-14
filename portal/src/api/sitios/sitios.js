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
