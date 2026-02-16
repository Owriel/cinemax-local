"""
Esquemas unificados de Media (películas + series).
Usados por el router /api/media para el frontend.
"""
from pydantic import BaseModel
from typing import Optional, List
from app.schemas.comunes import GeneroSchema, ActorSchema


# ─── Respuestas unificadas ────────────────────────────────

class MediaResumen(BaseModel):
    """Tarjeta de contenido para carruseles y grids."""
    id: int
    tipo: str                                  # "pelicula" o "serie"
    titulo: str
    titulo_original: Optional[str] = None
    anio: Optional[int] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    resolucion: Optional[str] = None
    valoracion: Optional[float] = None
    sinopsis: Optional[str] = None
    generos: List[GeneroSchema] = []

    class Config:
        from_attributes = True


class MediaHero(MediaResumen):
    """Datos para el Hero Banner principal."""
    duracion_minutos: Optional[int] = None
    codec_video: Optional[str] = None
    num_temporadas: Optional[int] = None       # Solo para series


class MediaDetalle(BaseModel):
    """Detalle completo de una película o serie."""
    id: int
    tipo: str
    titulo: str
    titulo_original: Optional[str] = None
    anio: Optional[int] = None
    sinopsis: Optional[str] = None
    valoracion: Optional[float] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    tmdb_id: Optional[int] = None

    # Info técnica
    resolucion: Optional[str] = None
    formato: Optional[str] = None
    duracion_minutos: Optional[int] = None
    tamanio_gb: Optional[float] = None
    codec_video: Optional[str] = None
    codec_audio: Optional[str] = None

    # Solo series
    num_temporadas: Optional[int] = None
    num_episodios: Optional[int] = None
    anio_fin: Optional[int] = None
    episodios: List[dict] = []

    # Relaciones
    generos: List[GeneroSchema] = []
    actores: List[ActorSchema] = []

    # Ruta local
    ruta_local: Optional[str] = None

    class Config:
        from_attributes = True


class MediaSimilar(BaseModel):
    """Película/serie similar de TMDB con flag de disponibilidad local."""
    tmdb_id: int
    titulo: str
    titulo_original: Optional[str] = None
    anio: Optional[int] = None
    poster_path: Optional[str] = None
    valoracion: Optional[float] = None
    sinopsis: Optional[str] = None
    en_local: bool = False                     # ¿La tengo en mi disco?
    local_id: Optional[int] = None             # ID local si la tengo
    local_tipo: Optional[str] = None           # "pelicula" o "serie"


class CarruselCategoria(BaseModel):
    """Un carrusel con su título y lista de contenido."""
    titulo: str
    slug: str                                  # Identificador único (ej: "accion", "recientes")
    items: List[MediaResumen] = []
