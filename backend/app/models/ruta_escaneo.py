"""
Modelo de rutas de escaneo.
Permite al usuario añadir/eliminar carpetas desde la interfaz web.
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime

from app.database import Base


class RutaEscaneo(Base):
    __tablename__ = "rutas_escaneo"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ruta = Column(String, unique=True, nullable=False)
    tipo = Column(String, nullable=False, default="auto")  # "peliculas", "series", "auto"
    activa = Column(Boolean, default=True)
    ultimo_escaneo = Column(DateTime, nullable=True)
    archivos_encontrados = Column(Integer, default=0)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
