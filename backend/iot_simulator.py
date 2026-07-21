import requests
import random
import time


API_URL = "http://127.0.0.1:8000/iot/update/"


contenedores = [
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    8,
    9,
    10
]


def simular_sensor():

    while True:

        contenedor_id = random.choice(
            contenedores
        )


        nuevo_nivel = random.randint(
            10,
            100
        )


        datos = {

            "contenedor_id":
                contenedor_id,

            "porcentaje":
                nuevo_nivel
        }


        try:

            respuesta = requests.post(
                API_URL,
                json=datos
            )


            print(
                "Sensor enviado:",
                datos
            )


            print(
                respuesta.json()
            )


        except Exception as e:

            print(
                "Error:",
                e
            )


        time.sleep(10)



if __name__ == "__main__":

    simular_sensor()