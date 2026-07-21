from datetime import datetime
from typing import Optional

from pydantic import BaseModel


# ============================================================
# ZONAS
# ============================================================

class ZonaCreate(BaseModel):
    nombre: str
    descripcion: Optional[str] = None


class ZonaResponse(ZonaCreate):
    id: int

    class Config:
        from_attributes = True


# ============================================================
# CONTENEDORES
# ============================================================

class ContenedorCreate(BaseModel):
    zona_id: Optional[int] = None
    codigo_qr: str
    lat: float
    lon: float


class ContenedorResponse(BaseModel):
    id: int
    zona_id: Optional[int]
    codigo_qr: str
    estado_actual: str
    porcentaje_llenado_actual: int
    lat: float
    lon: float
    ultima_actualizacion: datetime

    class Config:
        from_attributes = True


# ============================================================
# REPORTES QR
# ============================================================

class ReporteQRCreate(BaseModel):
    contenedor_id: int
    tipo_reporte: str
    comentario: Optional[str] = None


class ReporteQRResponse(ReporteQRCreate):
    id: int
    fecha_reporte: datetime
    atendido: bool

    class Config:
        from_attributes = True


# ============================================================
# RUTAS
# ============================================================

class RutaResponse(BaseModel):
    id: int
    camion_id: int

    orden_visita: list[int]

    distancia_total_metros: float
    tiempo_estimado_segundos: int

    estado_ruta: str
    fecha_creacion: datetime

    # Coordenadas de la polilínea para Leaflet
    geometria: list[list[float]]

    class Config:
        from_attributes = True


# ============================================================
# CAMIONES
# ============================================================

class CamionCreate(BaseModel):
    placa: str
    modelo: Optional[str] = None
    capacidad_max_kg: Optional[float] = 5000.0


class CamionResponse(CamionCreate):
    id: int
    estado: str
    fecha_registro: datetime

    class Config:
        from_attributes = True