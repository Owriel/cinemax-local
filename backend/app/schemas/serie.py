"""Esquemas para series."""
from pydantic import BaseModel
from typing import Optional, List
from app.schemas.comunes import GeneroSchema, ActorSchema


class EpisodioSchema(BaseModel):
    id: int
    temporada: int
    numero: int
    titulo: Optional[str] = None
    resolucion: Optional[str] = None
    duracion_minutos: Optional[int] = None

    class Config:
        from_attributes = True


class SerieResumen(BaseModel):
    id: int
    titulo: str
    anio_inicio: Optional[int] = None
    poster_path: Optional[str] = None
    num_temporadas: Optional[int] = None
    valoracion: Optional[float] = None
    generos: List[GeneroSchema] = []

    class Config:
        from_attributes = True


class SerieDetalle(SerieResumen):
    titulo_original: Optional[str] = None
    sinopsis: Optional[str] = None
    backdrop_path: Optional[str] = None
    anio_fin: Optional[int] = None
    ruta_carpeta: str
    num_episodios: Optional[int] = None
    actores: List[ActorSchema] = []
    episodios: List[EpisodioSchema] = []

    class Config:
        from_attributes = True
