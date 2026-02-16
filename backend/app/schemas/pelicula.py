"""Esquemas para películas."""
from pydantic import BaseModel
from typing import Optional, List
from app.schemas.comunes import GeneroSchema, ActorSchema


class PeliculaResumen(BaseModel):
    """Datos mínimos para tarjetas y carruseles."""
    id: int
    titulo: str
    anio: Optional[int] = None
    poster_path: Optional[str] = None
    resolucion: Optional[str] = None
    valoracion: Optional[float] = None
    generos: List[GeneroSchema] = []

    class Config:
        from_attributes = True


class PeliculaDetalle(PeliculaResumen):
    """Datos completos para la vista de detalle."""
    titulo_original: Optional[str] = None
    sinopsis: Optional[str] = None
    backdrop_path: Optional[str] = None
    ruta_archivo: str
    formato: Optional[str] = None
    duracion_minutos: Optional[int] = None
    tamanio_gb: Optional[float] = None
    codec_video: Optional[str] = None
    codec_audio: Optional[str] = None
    actores: List[ActorSchema] = []

    class Config:
        from_attributes = True
