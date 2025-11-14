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
