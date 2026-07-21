import {MapContainer,TileLayer,Marker,Popup,Polyline} from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import useContenedores from "../hooks/useContenedores";

delete L.Icon.Default.prototype._getIconUrl;

L.Icon.Default.mergeOptions({
  iconRetinaUrl:"https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl:"https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl:"https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});

const GARAJE=[-16.535331,-68.074350];
const RELLENO=[-16.555393,-68.131637];

const iconoGaraje=new L.Icon({
  iconUrl:"https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-blue.png",
  shadowUrl:"https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize:[25,41],
  iconAnchor:[12,41]
});

const iconoRelleno=new L.Icon({
  iconUrl:"https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-black.png",
  shadowUrl:"https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize:[25,41],
  iconAnchor:[12,41]
});

const iconoParada=new L.Icon({
  iconUrl:"https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-violet.png",
  shadowUrl:"https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize:[25,41],
  iconAnchor:[12,41]
});

const getColorContenedor=(porcentaje)=>{
  if(porcentaje<=40)return "green";
  if(porcentaje<=75)return "orange";
  return "red";
};

const crearIconoContenedor=(color)=>new L.Icon({
  iconUrl:`https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-${color}.png`,
  shadowUrl:"https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize:[25,41],
  iconAnchor:[12,41],
  popupAnchor:[1,-34],
  shadowSize:[41,41]
});

function MapComponent({height="650px",ruta=null}){

  const {contenedores,loading,error}=useContenedores();

  if(loading){
    return(
      <div style={{height,display:"flex",justifyContent:"center",alignItems:"center"}}>
        Cargando contenedores...
      </div>
    );
  }

  if(error){
    return(
      <div style={{height,display:"flex",justifyContent:"center",alignItems:"center",color:"red"}}>
        Error cargando contenedores
      </div>
    );
  }

  return(
    <MapContainer
      center={[-16.5000,-68.1500]}
      zoom={13}
      style={{height,width:"100%",borderRadius:"20px"}}
    >

      <TileLayer
        attribution="&copy; OpenStreetMap"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      <Marker position={GARAJE} icon={iconoGaraje}>
        <Popup>
          <strong>🚛 Garaje Municipal</strong>
          <br/>
          Achumani
        </Popup>
      </Marker>

      <Marker position={RELLENO} icon={iconoRelleno}>
        <Popup>
          <strong>🏭 Relleno Sanitario</strong>
          <br/>
          Saka Churu
        </Popup>
      </Marker>

      {
        ruta?.geometria &&
        <Polyline
          positions={ruta.geometria}
          pathOptions={{
            color:"#1565C0",
            weight:6,
            opacity:0.85
          }}
        />
      }

      {
        ruta?.orden_visita &&
        ruta.orden_visita.map((id,index)=>{

          const contenedor=contenedores.find(c=>c.id===id);

          if(!contenedor)return null;

          return(
            <Marker
              key={`ruta-${id}`}
              position={[contenedor.lat,contenedor.lon]}
              icon={iconoParada}
            >
              <Popup>
                <h3>🚛 Parada {index+1}</h3>
                <p>
                  Contenedor:
                  <strong> {contenedor.codigo_qr}</strong>
                </p>
                <p>
                  Nivel: {contenedor.porcentaje_llenado_actual}%
                </p>
              </Popup>
            </Marker>
          );
        })
      }

      {
        contenedores.map(contenedor=>(
          <Marker
            key={contenedor.id}
            position={[contenedor.lat,contenedor.lon]}
            icon={crearIconoContenedor(getColorContenedor(contenedor.porcentaje_llenado_actual))}
          >
            <Popup>
              <div>
                <h3>🗑️ {contenedor.codigo_qr}</h3>
                <strong>Estado:</strong> {contenedor.estado_actual}
                <br/>
                <strong>Nivel:</strong> {contenedor.porcentaje_llenado_actual}%
                <br/>
                <strong>Zona:</strong> {contenedor.zona_id}
                <br/>
                <br/>
                <strong>Última actualización:</strong>
                <br/>
                {new Date(contenedor.ultima_actualizacion).toLocaleString()}
              </div>
            </Popup>
          </Marker>
        ))
      }

    </MapContainer>
  );
}

export default MapComponent;