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

export async function getSitiosRecientes(){
  const response = await axios.get(`${API_URL}/sites/recent`);
  return response.data;
}
