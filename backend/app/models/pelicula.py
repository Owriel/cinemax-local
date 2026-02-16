"""Modelo de películas y tablas de relación."""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class PeliculaGenero(Base):
    """Tabla intermedia película ↔ género."""
    __tablename__ = "pelicula_genero"

    pelicula_id = Column(Integer, ForeignKey("peliculas.id"), primary_key=True)
    genero_id = Column(Integer, ForeignKey("generos.id"), primary_key=True)


class PeliculaActor(Base):
    """Tabla intermedia película ↔ actor."""
    __tablename__ = "pelicula_actor"

    pelicula_id = Column(Integer, ForeignKey("peliculas.id"), primary_key=True)
    actor_id = Column(Integer, ForeignKey("actores.id"), primary_key=True)
    personaje = Column(String, nullable=True)


class Pelicula(Base):
    __tablename__ = "peliculas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String, nullable=False, index=True)
    titulo_original = Column(String, nullable=True)
    anio = Column(Integer, nullable=True)
    sinopsis = Column(String, nullable=True)
    valoracion = Column(Float, nullable=True)

    # TMDB
    tmdb_id = Column(Integer, unique=True, index=True, nullable=True)
    poster_path = Column(String, nullable=True)
    backdrop_path = Column(String, nullable=True)

    # Archivo local
    ruta_archivo = Column(String, unique=True, nullable=False)
    formato = Column(String, nullable=True)       # mkv, mp4, etc.
    resolucion = Column(String, nullable=True)     # 4K, 1080p, 720p
    duracion_minutos = Column(Integer, nullable=True)
    tamanio_gb = Column(Float, nullable=True)
    codec_video = Column(String, nullable=True)
    codec_audio = Column(String, nullable=True)

    fecha_escaneo = Column(DateTime, default=datetime.utcnow)

    # Relaciones
    generos = relationship("Genero", secondary="pelicula_genero", lazy="selectin")
    actores = relationship("Actor", secondary="pelicula_actor", lazy="selectin")
