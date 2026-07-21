import { useEffect, useState } from "react";
import MapComponent from "../components/MapContainer";
import {
  obtenerEstado,
  obtenerEstadisticas,
  obtenerReportesQR,
  obtenerRutasDashboard,
  obtenerCamionesDisponibles,
  generarRutaOptima
} from "../services/api";
import "../styles/dashboard.css";

function Dashboard() {
  const [backendInfo, setBackendInfo] = useState(null);
  const [stats, setStats] = useState(null);
  const [reportes, setReportes] = useState([]);
  const [rutas, setRutas] = useState(null);
  const [camiones, setCamiones] = useState([]);
  const [camionSeleccionado, setCamionSeleccionado] = useState("");
  const [rutaGenerada, setRutaGenerada] = useState(null);
  const [generandoRuta, setGenerandoRuta] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const cargarDatos = async () => {
      try {
        const estadoBackend = await obtenerEstado();
        setBackendInfo(estadoBackend.data);

        const estadisticas = await obtenerEstadisticas();
        setStats(estadisticas.data);

        const reportesQR = await obtenerReportesQR();
        setReportes(reportesQR.data);

        const rutasDashboard = await obtenerRutasDashboard();
        setRutas(rutasDashboard.data);

        const camionesDisponibles = await obtenerCamionesDisponibles();
        setCamiones(camionesDisponibles.data);

      } catch(error) {
        console.error(
          "Error cargando dashboard:",
          error
        );
      } finally {
        setLoading(false);
      }
    };

    cargarDatos();
  }, []);

 const generarRuta = async () => {

  if(!camionSeleccionado){
    alert("Seleccione un camión primero");
    return;
  }

  try {

    setGenerandoRuta(true);

    const respuesta = await generarRutaOptima(
      camionSeleccionado
    );

    setRutaGenerada(
      respuesta.data
    );

    console.log(
      "Ruta generada:",
      respuesta.data
    );

    alert(
      "Ruta generada correctamente"
    );

  } catch(error) {

    console.error(
      "Error generando ruta:",
      error
    );

    alert(
      "No se pudo generar la ruta"
    );

  } finally {

    setGenerandoRuta(false);

  }

};

  const statistics = stats
    ? [
        {
          title:"Contenedores",
          value:stats.total_contenedores,
          description:"Registrados"
        },
        {
          title:"Vacíos",
          value:stats.contenedores_vacios,
          description:"Disponibles"
        },
        {
          title:"Alertas",
          value:stats.contenedores_criticos,
          description:"Nivel crítico"
        },
        {
          title:"Llenos",
          value:stats.contenedores_llenos,
          description:"Recolección necesaria"
        },
        {
          title:"Rutas",
          value:rutas?.rutas_activas ?? 0,
          description:"Activas"
        }
      ]
    : [];

  return (
    <div className="page">

      <div className="dashboard-header">
        <div>
          <h1>
            Dashboard Municipal
          </h1>

          <p>
            Monitoreo inteligente de residuos sólidos urbanos
          </p>
        </div>
      </div>

      <div className="card" style={{marginBottom:"20px"}}>

        {
          loading ?

          (
            <p>
              Conectando con backend...
            </p>
          )

          :

          backendInfo ?

          (
            <div>

              <h3>
                {backendInfo.proyecto}
              </h3>

              <p>
                {backendInfo.mensaje}
              </p>

              <div
                style={{
                  display:"inline-flex",
                  alignItems:"center",
                  gap:"8px",
                  padding:"6px 12px",
                  borderRadius:"999px",
                  background:"#E8F5E9",
                  color:"#2E7D32",
                  fontWeight:600
                }}
              >

                <span
                  style={{
                    width:10,
                    height:10,
                    borderRadius:"50%",
                    background:"#2E7D32",
                    display:"inline-block"
                  }}
                />

                Backend:
                {" "}
                {backendInfo.status}

              </div>

            </div>
          )

          :

          (
            <div>
              <h3>
                Backend desconectado
              </h3>

              <p>
                No se pudo conectar con FastAPI
              </p>
            </div>
          )
        }

      </div>

      <div className="stats-grid">

        {
          statistics.map(
            (item,index)=>(

              <div
                className="stat-card"
                key={index}
              >

                <span>
                  {item.title}
                </span>

                <h2>
                  {item.value}
                </h2>

                <small>
                  {item.description}
                </small>

              </div>

            )
          )

        }

      </div>

      <div className="dashboard-grid">

        <div className="card map-preview">

          <div className="card-header">
            <h3>
              🗺️ Ruta inteligente de recolección
            </h3>
          </div>

          <MapComponent
            height="450px"
            ruta={rutaGenerada}
          />

        </div>

        <div className="card complaints-preview">

          <h3>
            Últimos Reportes QR
          </h3>

          {
            reportes.length === 0 ?

            (
              <p>
                No existen reportes ciudadanos
              </p>
            )

            :

            (
              reportes.slice(0,5).map(
                reporte => (

                  <div
                    className="complaint-item"
                    key={reporte.id}
                  >

                    <strong>
                      Contenedor #{reporte.contenedor_id}
                    </strong>

                    <p>
                      {reporte.tipo_reporte}
                    </p>

                    <span>
                      {
                        reporte.comentario ||
                        "Sin comentario"
                      }
                    </span>

                  </div>

                )
              )
            )

          }

        </div>

      </div>

      <div className="card">

        <h3>
          🚛 Rutas Inteligentes
        </h3>

        {
          rutas ?

          (
            <div>

              <p>
                Rutas activas:
                {" "}
                <strong>
                  {rutas.rutas_activas}
                </strong>
              </p>

              <p>
                {rutas.mensaje}
              </p>

              <select
                value={camionSeleccionado}
                onChange={
                  e =>
                  setCamionSeleccionado(
                    e.target.value
                  )
                }
                style={{
                  padding:"8px",
                  width:"250px",
                  marginBottom:"15px"
                }}
              >

                <option value="">
                  Seleccione camión
                </option>

                {
                  camiones.map(
                    camion => (

                      <option
                        key={camion.id}
                        value={camion.id}
                      >

                        {camion.placa}
                        {" - "}
                        {camion.modelo}

                      </option>

                    )
                  )
                }

              </select>

              <br/>

              <button
                onClick={generarRuta}
                disabled={generandoRuta}
                style={{
                  padding:"10px 18px",
                  borderRadius:"8px",
                  border:"none",
                  cursor:"pointer"
                }}
              >
                {
                  generandoRuta
                  ?
                  "Calculando ruta..."
                  :
                  "Generar ruta óptima"
                }

              </button>
            
              {
                rutaGenerada &&

                (
                  <div
                    style={{
                      marginTop:"20px"
                    }}
                  >

                    <h4>
                      🚛 Ruta generada
                    </h4>

                    <p>
                      Estado:
                      {" "}
                      <strong>
                        {rutaGenerada.estado_ruta}
                      </strong>
                    </p>

                    <p>
                      Distancia:
                      {" "}
                      <strong>
                        {
                          (
                            rutaGenerada.distancia_total_metros / 1000
                          ).toFixed(2)
                        }
                        km
                      </strong>
                    </p>

                    <p>
                      Tiempo estimado:
                      {" "}
                      <strong>
                        {
                          (
                            rutaGenerada.tiempo_estimado_segundos / 60
                          ).toFixed(0)
                        }
                        minutos
                      </strong>
                    </p>

                    <p>
                      Contenedores programados:
                      {" "}
                      <strong>
                        {rutaGenerada.orden_visita.length}
                      </strong>
                    </p>

                    <pre>
                      {
                        JSON.stringify(
                          rutaGenerada.orden_visita,
                          null,
                          2
                        )
                      }
                    </pre>

                  </div>
                )
              }

            </div>
          )

          :

          (
            <p>
              Cargando rutas...
            </p>
          )

        }

      </div>

    </div>
  );
}

export default Dashboard;