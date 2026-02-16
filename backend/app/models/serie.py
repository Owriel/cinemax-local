"""Modelo de series, episodios y tablas de relación."""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class SerieGenero(Base):
    __tablename__ = "serie_genero"
    serie_id = Column(Integer, ForeignKey("series.id"), primary_key=True)
    genero_id = Column(Integer, ForeignKey("generos.id"), primary_key=True)


class SerieActor(Base):
    __tablename__ = "serie_actor"
    serie_id = Column(Integer, ForeignKey("series.id"), primary_key=True)
    actor_id = Column(Integer, ForeignKey("actores.id"), primary_key=True)
    personaje = Column(String, nullable=True)


class Serie(Base):
    __tablename__ = "series"

    id = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String, nullable=False, index=True)
    titulo_original = Column(String, nullable=True)
    anio_inicio = Column(Integer, nullable=True)
    anio_fin = Column(Integer, nullable=True)
    sinopsis = Column(String, nullable=True)
    valoracion = Column(Float, nullable=True)

    # TMDB
    tmdb_id = Column(Integer, unique=True, index=True, nullable=True)
    poster_path = Column(String, nullable=True)
    backdrop_path = Column(String, nullable=True)

    # Archivo local
    ruta_carpeta = Column(String, unique=True, nullable=False)
    num_temporadas = Column(Integer, nullable=True)
    num_episodios = Column(Integer, nullable=True)

    fecha_escaneo = Column(DateTime, default=datetime.utcnow)

    # Relaciones
    generos = relationship("Genero", secondary="serie_genero", lazy="selectin")
    actores = relationship("Actor", secondary="serie_actor", lazy="selectin")
    episodios = relationship("Episodio", back_populates="serie", lazy="selectin")


class Episodio(Base):
    __tablename__ = "episodios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    serie_id = Column(Integer, ForeignKey("series.id"), nullable=False)
    temporada = Column(Integer, nullable=False)
    numero = Column(Integer, nullable=False)
    titulo = Column(String, nullable=True)

    # Archivo
    ruta_archivo = Column(String, unique=True, nullable=False)
    formato = Column(String, nullable=True)
    resolucion = Column(String, nullable=True)
    duracion_minutos = Column(Integer, nullable=True)

    # Relación
    serie = relationship("Serie", back_populates="episodios")
