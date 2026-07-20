import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import L from "leaflet";

import "leaflet/dist/leaflet.css";

import useContenedores from "../hooks/useContenedores";


// Configuración base de Leaflet
delete L.Icon.Default.prototype._getIconUrl;

L.Icon.Default.mergeOptions({
  iconRetinaUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",

  iconUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",

  shadowUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});


// ================================
// Determinar color del contenedor
// ================================
const getColorContenedor = (porcentaje) => {

  if (porcentaje <= 40) {
    return "green";
  }

  if (porcentaje <= 75) {
    return "orange";
  }

  return "red";
};


// ================================
// Crear icono personalizado
// ================================
const crearIconoContenedor = (color) => {

  return new L.Icon({

    iconUrl:
      `https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-${color}.png`,

    shadowUrl:
      "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",

    iconSize: [
      25,
      41
    ],

    iconAnchor: [
      12,
      41
    ],

    popupAnchor: [
      1,
      -34
    ],

    shadowSize: [
      41,
      41
    ],

  });

};



function MapComponent({ height = "650px" }) {


  const {
    contenedores,
    loading,
    error
  } = useContenedores();



  // ================================
  // Estado de carga
  // ================================
  if (loading) {

    return (

      <div
        style={{
          height,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          fontSize: "18px",
        }}
      >
        Cargando contenedores...
      </div>

    );

  }



  // ================================
  // Error API
  // ================================
  if (error) {

    return (

      <div
        style={{
          height,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          color: "red",
          fontWeight: "bold",
        }}
      >
        Error al cargar los contenedores
      </div>

    );

  }



  return (

    <MapContainer

      center={[
        -16.5000,
        -68.1500
      ]}

      zoom={13}

      style={{
        height,
        width: "100%",
        borderRadius: "20px",
      }}

    >


      <TileLayer

        attribution="&copy; OpenStreetMap"

        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"

      />



      {
        contenedores.map((contenedor) => (


          <Marker

            key={contenedor.id}

            position={[
              contenedor.lat,
              contenedor.lon
            ]}


            icon={
              crearIconoContenedor(
                getColorContenedor(
                  contenedor.porcentaje_llenado_actual
                )
              )
            }

          >



            <Popup>


              <div>


                <h3>
                  🗑️ {contenedor.codigo_qr}
                </h3>



                <strong>
                  Estado:
                </strong>

                {" "}

                {contenedor.estado_actual}



                <br />



                <strong>
                  Nivel:
                </strong>

                {" "}

                {contenedor.porcentaje_llenado_actual}%



                <br />



                <strong>
                  Zona:
                </strong>

                {" "}

                {contenedor.zona_id}



                <br />

                <br />



                <strong>
                  Última actualización:
                </strong>



                <br />



                {
                  new Date(
                    contenedor.ultima_actualizacion
                  ).toLocaleString()
                }



              </div>


            </Popup>



          </Marker>


        ))
      }



    </MapContainer>

  );

}


export default MapComponent;