import api from "./api";

export const obtenerContenedores = async () => {

    const response = await api.get("/contenedores/");

    return response.data;

};