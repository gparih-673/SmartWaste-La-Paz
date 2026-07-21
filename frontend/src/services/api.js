import axios from "axios";


const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
});


export const obtenerEstado = () => {
  return api.get("/");
};


export const obtenerContenedores = () => {
  return api.get("/contenedores/");
};

export const obtenerEstadisticas = () => {
  return api.get("/dashboard/stats/");
};

export const obtenerReportesQR = () => {
  return api.get("/reportes-qr/");
};

export const obtenerRutasDashboard = () => {
  return api.get("/dashboard/rutas/");
};

export const obtenerCamionesDisponibles = () => {
  return api.get("/camiones/disponibles/");
};

export const generarRutaOptima = (camion_id) => {
  return api.post(
    `/rutas/generar-hoja-ruta/?camion_id=${camion_id}`
  );
};

export default api;