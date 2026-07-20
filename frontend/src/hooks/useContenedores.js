import { useEffect, useState } from "react";
import { obtenerContenedores } from "../services/contenedorService";

export default function useContenedores() {

    const [contenedores, setContenedores] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {

        const cargar = async () => {

            try {

                const datos = await obtenerContenedores();

                setContenedores(datos);

            } catch (err) {

                console.error(err);

                setError(err);

            } finally {

                setLoading(false);

            }

        };

        cargar();

    }, []);

    return {
        contenedores,
        loading,
        error
    };

}