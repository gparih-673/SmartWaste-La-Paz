import { useEffect, useState } from "react";

import MapComponent from "../components/MapContainer";

import {
  obtenerEstado,
  obtenerEstadisticas,
  obtenerReportesQR,
} from "../services/api";

import "../styles/dashboard.css";


function Dashboard() {


  // ===============================
  // Estados
  // ===============================

  const [backendInfo, setBackendInfo] = useState(null);

  const [stats, setStats] = useState(null);

  const [reportes, setReportes] = useState([]);

  const [loading, setLoading] = useState(true);




  // ===============================
  // Cargar datos reales
  // ===============================

  useEffect(() => {


    const cargarDatos = async () => {


      try {


        const estadoBackend = await obtenerEstado();

        setBackendInfo(
          estadoBackend.data
        );



        const estadisticas = await obtenerEstadisticas();

        setStats(
          estadisticas.data
        );



        const reportesQR = await obtenerReportesQR();

        setReportes(
          reportesQR.data
        );



        console.log(
          "Dashboard estadísticas:",
          estadisticas.data
        );


        console.log(
          "Reportes QR:",
          reportesQR.data
        );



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






  // ===============================
  // Estadísticas
  // ===============================


  const statistics = stats
    ? [

        {
          title: "Contenedores",
          value: stats.total_contenedores,
          description: "Registrados"
        },


        {
          title: "Vacíos",
          value: stats.contenedores_vacios,
          description: "Disponibles"
        },


        {
          title: "Alertas",
          value: stats.contenedores_criticos,
          description: "Nivel crítico"
        },


        {
          title: "Llenos",
          value: stats.contenedores_llenos,
          description: "Recolección necesaria"
        },


      ]

    : [];







  return (


    <div className="page">



      {/* ===============================
          HEADER
      =============================== */}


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







      {/* ===============================
          ESTADO BACKEND
      =============================== */}


      <div
        className="card"
        style={{
          marginBottom:"20px"
        }}
      >


        {
          loading ? (


            <p>
              Conectando con backend...
            </p>



          )

          :

          backendInfo ? (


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

                  fontWeight:600,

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








      {/* ===============================
          TARJETAS ESTADÍSTICAS
      =============================== */}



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









      {/* ===============================
          MAPA + REPORTES QR
      =============================== */}



      <div className="dashboard-grid">







        {/* MAPA */}


        <div
          className="card map-preview"
        >


          <div
            className="card-header"
          >


            <h3>
              Ubicación de Contenedores
            </h3>


          </div>




          <MapComponent
            height="450px"
          />



        </div>










        {/* REPORTES QR */}



        <div
          className="card complaints-preview"
        >



          <h3>
            Últimos Reportes QR
          </h3>





          {

            reportes.length === 0 ? (


              <p>
                No existen reportes ciudadanos
              </p>



            )

            :



            reportes
              .slice(0,5)
              .map(

                (reporte)=>(


                  <div

                    className="complaint-item"

                    key={reporte.id}

                  >



                    <strong>

                      Contenedor #
                      {reporte.contenedor_id}

                    </strong>




                    <p>

                      {reporte.tipo_reporte}

                    </p>




                    <span>

                      {
                        reporte.comentario
                        ||
                        "Sin comentario"
                      }

                    </span>



                  </div>



                )

              )

          }





        </div>






      </div>





    </div>


  );

}



export default Dashboard;