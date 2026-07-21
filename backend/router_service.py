import requests
from typing import Dict, List, Tuple


class OSRMService:
    def __init__(self):
        self.base_url = "http://router.project-osrm.org"

    def calcular_ruta_real(
        self,
        puntos: List[Tuple[float, float]]
    ) -> Dict:
        """
        Calcula una ruta entre dos o más puntos utilizando OSRM.

        Parámetro:
            puntos = [(lat, lon), (lat, lon), ...]

        Retorna:
            {
                exito,
                distancia_metros,
                tiempo_segundos,
                geometria
            }
        """

        if len(puntos) < 2:
            return {
                "exito": False,
                "error": "Se necesitan al menos dos puntos."
            }

        coordenadas = ";".join(
            f"{lon},{lat}" for lat, lon in puntos
        )

        url = (
            f"{self.base_url}/route/v1/driving/"
            f"{coordenadas}"
            "?overview=full"
            "&geometries=geojson"
            "&steps=false"
        )

        try:
            respuesta = requests.get(url, timeout=10)
            respuesta.raise_for_status()

            datos = respuesta.json()

            if datos.get("code") != "Ok":
                return {
                    "exito": False,
                    "error": f"OSRM Error: {datos.get('code')}"
                }

            ruta = datos["routes"][0]

            geometria = [
                [lat, lon]
                for lon, lat in ruta["geometry"]["coordinates"]
            ]

            return {
                "exito": True,
                "distancia_metros": ruta["distance"],
                "tiempo_segundos": ruta["duration"],
                "geometria": geometria
            }

        except requests.exceptions.RequestException as e:
            return {
                "exito": False,
                "error": str(e)
            }

    def optimizar_viaje_multiples_puntos(
        self,
        puntos: List[Tuple[float, float]]
    ) -> Dict:
        """
        Optimiza una ruta pasando por múltiples puntos.

        El primer punto debe ser el garaje.
        El último punto normalmente es el relleno sanitario.

        Devuelve:
            - orden óptimo de visita
            - distancia total
            - tiempo total
            - geometría completa para Leaflet
        """

        if len(puntos) < 2:
            return {
                "exito": False,
                "error": "Se necesitan al menos dos puntos."
            }

        coordenadas = ";".join(
            f"{lon},{lat}" for lat, lon in puntos
        )

        url = (
            f"{self.base_url}/trip/v1/driving/"
            f"{coordenadas}"
            "?source=first"
            "&overview=full"
            "&geometries=geojson"
        )

        try:
            respuesta = requests.get(url, timeout=15)
            respuesta.raise_for_status()

            datos = respuesta.json()

            if datos.get("code") != "Ok":
                return {
                    "exito": False,
                    "error": f"OSRM Trip Error: {datos.get('code')}"
                }

            viaje = datos["trips"][0]

            orden_visita = [
                waypoint["waypoint_index"]
                for waypoint in datos["waypoints"]
            ]

            geometria = [
                [lat, lon]
                for lon, lat in viaje["geometry"]["coordinates"]
            ]

            return {
                "exito": True,
                "distancia_total_km": viaje["distance"] / 1000,
                "tiempo_total_minutos": viaje["duration"] / 60,
                "orden_visita_optimo": orden_visita,
                "geometria": geometria
            }

        except requests.exceptions.RequestException as e:
            return {
                "exito": False,
                "error": f"Error de conexión con OSRM: {str(e)}"
            }

        except Exception as e:
            return {
                "exito": False,
                "error": str(e)
            }