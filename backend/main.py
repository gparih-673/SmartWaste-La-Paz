import os
import cv2
import models
import schemas
import numpy as np
from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text, func
from sqlalchemy.orm import Session
from geoalchemy2.functions import ST_X, ST_Y  
from vision_service import VisionService
from datetime import datetime
from router_service import OSRMService
from database import engine, Base, get_db
from prediction_service import PredictionService
from router_service import OSRMService

osrm_servicio = OSRMService()
vision_servicio = VisionService()

with engine.connect() as conn:
    conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
    conn.commit()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartWaste API",
    description="Sistema Inteligente de Gestión de Residuos Urbanos",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "status": "online",
        "proyecto": "SmartWaste La Paz",
        "mensaje": "¡El backend está vivo y conectado a PostGIS! Hola Mundo:D"
    }
# ============================================================
# LISTAR REPORTES QR
# ============================================================

@app.get(
    "/reportes-qr/",
    response_model=list[schemas.ReporteQRResponse],
    tags=["Reportes QR Ciudadanos"]
)
def listar_reportes_qr(
    db: Session = Depends(get_db)
):

    reportes = db.query(
        models.ReporteQR
    ).order_by(
        models.ReporteQR.id.desc()
    ).all()


    return reportes
# ============================================================
# ENDPOINTS PARA ZONAS
# ============================================================

@app.post("/zonas/", response_model=schemas.ZonaResponse, tags=["Zonas"])
def crear_zona(zona: schemas.ZonaCreate, db: Session = Depends(get_db)):
    nueva_zona = models.Zona(nombre=zona.nombre, descripcion=zona.descripcion)
    db.add(nueva_zona)
    db.commit()
    db.refresh(nueva_zona)
    return nueva_zona
# ============================================================
# CAMIONES DISPONIBLES
# ============================================================

@app.get(
    "/camiones/disponibles/",
    response_model=list[schemas.CamionResponse],
    tags=["Gestión de Flota"]
)
def listar_camiones_disponibles(
    db: Session = Depends(get_db)
):

    camiones = db.query(
        models.Camion
    ).filter(
        models.Camion.estado == "disponible"
    ).all()


    return camiones
# ============================================================
# LISTAR CAMIONES
# ============================================================
@app.get(
    "/camiones/",
    response_model=list[schemas.CamionResponse],
    tags=["Gestión de Flota"]
)
def listar_camiones(
    db: Session = Depends(get_db)
):
    camiones = db.query(
        models.Camion
    ).all()
    return camiones
# ============================================================
# ENDPOINTS PARA CAMIONES
# ============================================================
@app.post(
    "/camiones/",
    response_model=schemas.CamionResponse,
    tags=["Gestión de Flota"]
)
def registrar_camion(
    camion: schemas.CamionCreate,
    db: Session = Depends(get_db)
):
    db_camion = db.query(
        models.Camion
    ).filter(
        models.Camion.placa == camion.placa
    ).first()
    if db_camion:
        raise HTTPException(
            status_code=400,
            detail="Esta placa ya está registrada en el sistema."
        )
    nuevo_camion = models.Camion(
        placa=camion.placa,
        modelo=camion.modelo,
        capacidad_max_kg=camion.capacidad_max_kg
    )
    db.add(nuevo_camion)
    db.commit()
    db.refresh(nuevo_camion)
    return nuevo_camion

@app.get(
    "/camiones/",
    response_model=list[schemas.CamionResponse],
    tags=["Gestión de Flota"]
)
def listar_camiones(
    db: Session = Depends(get_db)
):
    camiones = db.query(
        models.Camion
    ).all()
    return camiones

# ============================================================
# ENDPOINTS PARA CONTENEDORES
# ============================================================

@app.post("/contenedores/", response_model=schemas.ContenedorResponse, tags=["Contenedores"])
def crear_contenedor(contenedor: schemas.ContenedorCreate, db: Session = Depends(get_db)):
    # Validar si el código QR ya existe para evitar duplicados
    db_contenedor = db.query(models.Contenedor).filter(models.Contenedor.codigo_qr == contenedor.codigo_qr).first()
    if db_contenedor:
        raise HTTPException(status_code=400, detail="El código QR ya está registrado en otro contenedor.")

    # Convertir Lat y Lon flotantes en un punto geográfico (PostGIS)
    punto_geografico = func.ST_SetSRID(func.ST_MakePoint(contenedor.lon, contenedor.lat), 4326)

    nuevo_contenedor = models.Contenedor(
        zona_id=contenedor.zona_id,
        codigo_qr=contenedor.codigo_qr,
        ubicacion=punto_geografico,
        estado_actual="vacio",
        porcentaje_llenado_actual=0
    )
    
    db.add(nuevo_contenedor)
    db.commit()
    db.refresh(nuevo_contenedor)
    
    return schemas.ContenedorResponse(
        id=nuevo_contenedor.id,
        zona_id=nuevo_contenedor.zona_id,
        codigo_qr=nuevo_contenedor.codigo_qr,
        estado_actual=nuevo_contenedor.estado_actual,
        porcentaje_llenado_actual=nuevo_contenedor.porcentaje_llenado_actual,
        lat=contenedor.lat,
        lon=contenedor.lon,
        ultima_actualizacion=nuevo_contenedor.ultima_actualizacion
    )

@app.get("/contenedores/", response_model=list[schemas.ContenedorResponse], tags=["Contenedores"])
def listar_contenedores(db: Session = Depends(get_db)):
    resultados = db.query(
        models.Contenedor.id,
        models.Contenedor.zona_id,
        models.Contenedor.codigo_qr,
        models.Contenedor.estado_actual,
        models.Contenedor.porcentaje_llenado_actual,
        models.Contenedor.ultima_actualizacion,
        ST_X(models.Contenedor.ubicacion).label("lon"),
        ST_Y(models.Contenedor.ubicacion).label("lat")
    ).all()

    lista_respuesta = []
    for r in resultados:
        lista_respuesta.append(
            schemas.ContenedorResponse(
                id=r.id,
                zona_id=r.zona_id,
                codigo_qr=r.codigo_qr,
                estado_actual=r.estado_actual,
                porcentaje_llenado_actual=r.porcentaje_llenado_actual,
                lat=r.lat,
                lon=r.lon,
                ultima_actualizacion=r.ultima_actualizacion
            )
        )
    return lista_respuesta

# ============================================================
# ACTUALIZAR ESTADO DE CONTENEDOR
# ============================================================

@app.patch("/contenedores/{contenedor_id}/estado/", 
           response_model=schemas.ContenedorResponse,
           tags=["Contenedores"])
def actualizar_estado_contenedor(
    contenedor_id: int,
    estado: str,
    porcentaje: int,
    db: Session = Depends(get_db)
):

    contenedor = db.query(models.Contenedor).filter(
        models.Contenedor.id == contenedor_id
    ).first()

    if not contenedor:
        raise HTTPException(
            status_code=404,
            detail="Contenedor no encontrado"
        )

    estados_validos = [
        "vacio",
        "medio",
        "casi_lleno",
        "lleno",
        "desbordado"
    ]

    if estado not in estados_validos:
        raise HTTPException(
            status_code=400,
            detail="Estado inválido"
        )

    contenedor.estado_actual = estado
    contenedor.porcentaje_llenado_actual = porcentaje
    contenedor.ultima_actualizacion = datetime.utcnow()

    db.commit()
    db.refresh(contenedor)

    return schemas.ContenedorResponse(
        id=contenedor.id,
        zona_id=contenedor.zona_id,
        codigo_qr=contenedor.codigo_qr,
        estado_actual=contenedor.estado_actual,
        porcentaje_llenado_actual=contenedor.porcentaje_llenado_actual,
        lat=0,
        lon=0,
        ultima_actualizacion=contenedor.ultima_actualizacion
    )
# ============================================================
# SENSOR IOT - ACTUALIZACION AUTOMATICA DE LLENADO
# ============================================================

from pydantic import BaseModel


class SensorIoTUpdate(BaseModel):
    contenedor_id: int
    porcentaje: int


@app.post(
    "/iot/update/",
    tags=["IoT Sensores"]
)
def actualizar_sensor_iot(
    sensor: SensorIoTUpdate,
    db: Session = Depends(get_db)
):

    contenedor = db.query(
        models.Contenedor
    ).filter(
        models.Contenedor.id == sensor.contenedor_id
    ).first()


    if not contenedor:
        raise HTTPException(
            status_code=404,
            detail="Contenedor no encontrado"
        )


    if sensor.porcentaje < 0 or sensor.porcentaje > 100:
        raise HTTPException(
            status_code=400,
            detail="Porcentaje inválido"
        )


    contenedor.porcentaje_llenado_actual = sensor.porcentaje


    if sensor.porcentaje < 30:
        contenedor.estado_actual = "vacio"

    elif sensor.porcentaje < 60:
        contenedor.estado_actual = "medio"

    elif sensor.porcentaje < 85:
        contenedor.estado_actual = "casi_lleno"

    elif sensor.porcentaje < 100:
        contenedor.estado_actual = "lleno"

    else:
        contenedor.estado_actual = "desbordado"


    contenedor.ultima_actualizacion = datetime.utcnow()


    db.commit()
    db.refresh(contenedor)


    return {

        "mensaje": "Sensor IoT actualizado correctamente",

        "contenedor_id": contenedor.id,

        "nuevo_estado":
            contenedor.estado_actual,

        "porcentaje":
            contenedor.porcentaje_llenado_actual

    }
# ============================================================
# ENDPOINTS PARA RUTAS
# ============================================================
@app.get("/rutas/calcular-distancia-prueba/", tags=["Rutas de Recolección"])
def probar_ruta_real(lat_inicio: float, lon_inicio: float, lat_fin: float, lon_fin: float):
    """
    Calcula la distancia y tiempo real entre dos puntos de la ciudad usando calles reales.
    """
    resultado = osrm_servicio.calcular_ruta_real([(lat_inicio, lon_inicio), (lat_fin, lon_fin)])
    
    if not resultado["exito"]:
        raise HTTPException(status_code=500, detail=resultado["error"])
        
    return {
        "mensaje": "Cálculo de ruta real exitoso",
        "distancia_km": resultado["distancia_metros"] / 1000, 
        "tiempo_minutos": resultado["tiempo_segundos"] / 60   
    }
# ============================================================
# LISTAR RUTAS
# ============================================================

@app.get(
    "/rutas/",
    tags=["Rutas de Recolección"]
)
def listar_rutas(
    db: Session = Depends(get_db)
):

    rutas = db.query(
        models.Ruta
    ).order_by(
        models.Ruta.id.desc()
    ).all()


    return rutas
@app.post("/vision/analizar-camara/{contenedor_id}/", tags=["Computer Vision"])
def analizar_foto_contenedor(contenedor_id: int, db: Session = Depends(get_db)):
    """
    Simula la recepción de una imagen desde una cámara IoT para un contenedor específico.
    Procesa la imagen, determina el nivel de llenado y actualiza la base de datos en tiempo real.
    """
    contenedor = db.query(models.Contenedor).filter(models.Contenedor.id == contenedor_id).first()
    if not contenedor:
        raise HTTPException(status_code=404, detail="Contenedor no encontrado.")

    ruta_ficticia = "test_contenedor.jpg"
    imagen_vacia = np.zeros((640, 640, 3), dtype=np.uint8)
    cv2.imwrite(ruta_ficticia, imagen_vacia)

    resultado_ia = vision_servicio.procesar_y_analizar_imagen(ruta_ficticia)
    
    if os.path.exists(ruta_ficticia):
        os.remove(ruta_ficticia)

    if not resultado_ia["exito"]:
        raise HTTPException(status_code=500, detail=resultado_ia["error"])

    nuevo_estado = resultado_ia["estado_detectado"]
    contenedor.estado_actual = nuevo_estado
    mapeo_porcentajes = {"vacio": 0, "medio": 40, "casi_lleno": 75, "lleno": 95, "desbordado": 100}
    contenedor.porcentaje_llenado_actual = mapeo_porcentajes[nuevo_estado]
    
    db.commit()
    db.refresh(contenedor)

    return {
        "mensaje": "Análisis de visión completado y estado actualizado",
        "contenedor_id": contenedor.id,
        "codigo_qr": contenedor.codigo_qr,
        "vision_valida": {
            "estado_detectado": nuevo_estado,
            "confianza": resultado_ia["confianza"],
            "porcentaje_estimado": contenedor.porcentaje_llenado_actual
        },
        "estado_actual_db": contenedor.estado_actual
    }

@app.post("/reportes-qr/", response_model=schemas.ReporteQRResponse, tags=["Reportes QR Ciudadanos"])
def crear_reporte_ciudadano(reporte: schemas.ReporteQRCreate, db: Session = Depends(get_db)):
    """
    Registra un reporte ciudadano mediante QR.
    Si el reporte es crítico ('emergencia' o 'contenedor_lleno'), altera la prioridad del contenedor en la DB.
    """
    contenedor = db.query(models.Contenedor).filter(models.Contenedor.id == reporte.contenedor_id).first()
    if not contenedor:
        raise HTTPException(status_code=404, detail="El contenedor escaneado no existe.")

    tipos_validos = ['contenedor_lleno', 'basura_alrededor', 'contenedor_roto', 'emergencia']
    if reporte.tipo_reporte not in tipos_validos:
        raise HTTPException(status_code=400, detail=f"Tipo de reporte inválido. Use uno de: {tipos_validos}")

    nuevo_reporte = models.ReporteQR(
        contenedor_id=reporte.contenedor_id,
        tipo_reporte=reporte.tipo_reporte,
        comentario=reporte.comentario
    )
    db.add(nuevo_reporte)

    if reporte.tipo_reporte == 'emergencia':
        contenedor.estado_actual = 'roto'
        contenedor.porcentaje_llenado_actual = 100 
    elif reporte.tipo_reporte == 'contenedor_lleno' or reporte.tipo_reporte == 'basura_alrededor':
        contenedor.estado_actual = 'desbordado'
        contenedor.porcentaje_llenado_actual = 100

    db.commit()
    db.refresh(nuevo_reporte)

    return nuevo_reporte



GARAJE_ACHUMANI = (-16.535331, -68.074350)
RELLENO_SAKA_CHURU = (-16.555393, -68.131637)

ia_servicio = PredictionService()

@app.post("/rutas/generar-hoja-ruta/", response_model=schemas.RutaResponse, tags=["Rutas de Recolección"])
def generar_ruta_del_dia(camion_id: int, db: Session = Depends(get_db)):
    """
    Verifica que el camión exista en la BD, evalúa los contenedores usando
    TensorFlow, YOLO o QR, calcula la ruta vial y la guarda en la tabla 'rutas'.
    """

    camion = db.query(models.Camion).filter(models.Camion.id == camion_id).first()

    if not camion:
        raise HTTPException(
            status_code=404,
            detail="El camión asignado no existe en la flota de la BD."
        )

    if camion.estado == "mantenimiento":
        raise HTTPException(
            status_code=400,
            detail="Este camión está en mantenimiento."
        )

    contenedores = db.query(
        models.Contenedor.id,
        models.Contenedor.codigo_qr,
        models.Contenedor.estado_actual,
        models.Contenedor.porcentaje_llenado_actual,
        ST_X(models.Contenedor.ubicacion).label("lon"),
        ST_Y(models.Contenedor.ubicacion).label("lat")
    ).all()

    puntos_a_recolectar = [GARAJE_ACHUMANI]
    ids_contenedores = []

    for c in contenedores:

        es_critico = (
            c.estado_actual in [
                "lleno",
                "desbordado",
                "roto"
            ]
            or c.porcentaje_llenado_actual >= 70
        )

        if not es_critico:

            datos_ia = {
                "zona": 1,
                "llenado_ayer": c.porcentaje_llenado_actual,
                "dia_semana_mañana": 2,
                "feria_ayer": 0,
                "num_contenedores": 10,
                "topografia": 1,
                "clima_mañana": 0,
                "bloqueo_ayer": 0
            }

            if ia_servicio.predecir_llenado(datos_ia) >= 70:
                es_critico = True

        if es_critico:
            puntos_a_recolectar.append((c.lat, c.lon))
            ids_contenedores.append(c.id)

    if len(puntos_a_recolectar) == 1:
        raise HTTPException(
            status_code=400,
            detail="No existen contenedores críticos."
        )

    puntos_a_recolectar.append(RELLENO_SAKA_CHURU)

    resultado_osrm = osrm_servicio.optimizar_viaje_multiples_puntos(
        puntos_a_recolectar
    )

    if not resultado_osrm["exito"]:
        raise HTTPException(
            status_code=500,
            detail=resultado_osrm["error"]
        )

    orden_visita = []

    for idx in resultado_osrm["orden_visita_optimo"]:

        if idx != 0 and idx != len(puntos_a_recolectar) - 1:
            orden_visita.append(
                ids_contenedores[idx - 1]
            )

    nueva_ruta = models.Ruta(
        camion_id=camion.id,
        orden_visita=orden_visita,
        distancia_total_metros=resultado_osrm["distancia_total_km"] * 1000,
        tiempo_estimado_segundos=int(
            resultado_osrm["tiempo_total_minutos"] * 60
        ),
        estado_ruta="pendiente"
    )

    camion.estado = "en_ruta"

    db.add(nueva_ruta)

    db.commit()

    db.refresh(nueva_ruta)

    return {
    "id": nueva_ruta.id,
    "camion_id": nueva_ruta.camion_id,
    "orden_visita": nueva_ruta.orden_visita,
    "distancia_total_metros": nueva_ruta.distancia_total_metros,
    "tiempo_estimado_segundos": nueva_ruta.tiempo_estimado_segundos,
    "estado_ruta": nueva_ruta.estado_ruta,
    "fecha_creacion": nueva_ruta.fecha_creacion,
    "geometria": resultado_osrm["geometria"]
}

# ============================================================
# DASHBOARD ESTADÍSTICAS
# ============================================================

@app.get("/dashboard/stats/", tags=["Dashboard"])
def obtener_estadisticas_dashboard(db: Session = Depends(get_db)):

    total_contenedores = db.query(
        models.Contenedor
    ).count()


    contenedores_criticos = db.query(
        models.Contenedor
    ).filter(
        models.Contenedor.porcentaje_llenado_actual >= 75
    ).count()


    contenedores_vacios = db.query(
        models.Contenedor
    ).filter(
        models.Contenedor.estado_actual == "vacio"
    ).count()


    contenedores_llenos = db.query(
        models.Contenedor
    ).filter(
        models.Contenedor.estado_actual.in_(
            [
                "lleno",
                "desbordado"
            ]
        )
    ).count()


    return {
        "total_contenedores": total_contenedores,
        "contenedores_vacios": contenedores_vacios,
        "contenedores_criticos": contenedores_criticos,
        "contenedores_llenos": contenedores_llenos
    }

    # ============================================================
# ENDPOINTS PARA DASHBOARD
# ============================================================


@app.get(
    "/dashboard/stats/",
    tags=["Dashboard"]
)
def obtener_estadisticas_dashboard(
    db: Session = Depends(get_db)
):

    total_contenedores = db.query(
        models.Contenedor
    ).count()


    contenedores_criticos = db.query(
        models.Contenedor
    ).filter(
        models.Contenedor.porcentaje_llenado_actual >= 75
    ).count()


    contenedores_vacios = db.query(
        models.Contenedor
    ).filter(
        models.Contenedor.estado_actual == "vacio"
    ).count()


    contenedores_llenos = db.query(
        models.Contenedor
    ).filter(
        models.Contenedor.estado_actual.in_(
            [
                "lleno",
                "desbordado"
            ]
        )
    ).count()


    return {

        "total_contenedores": total_contenedores,

        "contenedores_vacios": contenedores_vacios,

        "contenedores_criticos": contenedores_criticos,

        "contenedores_llenos": contenedores_llenos

    }





# ============================================================
# RESUMEN DE RUTAS PARA DASHBOARD
# ============================================================


@app.get(
    "/dashboard/rutas/",
    tags=["Dashboard"]
)
def resumen_rutas(
    db: Session = Depends(get_db)
):

    rutas_activas = db.query(
        models.Ruta
    ).filter(
        models.Ruta.estado_ruta == "pendiente"
    ).count()



    return {

        "rutas_activas": rutas_activas,

        "mensaje":
        "Sistema listo para optimizar rutas"

    }