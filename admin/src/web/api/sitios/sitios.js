// portal/src/api/sitios.js
import axios from "axios";

// URL base de tu backend Flask
const API_URL = "http://localhost:5000/api";

export async function getSitios() {
  const response = await axios.get(`${API_URL}/sitios`);
  return response.data;
}

export async function getSitioPorId(id) {
  const response = await axios.get(`${API_URL}/sitios/${id}`);
  return response.data;
}
