"""Modelo de géneros."""
from sqlalchemy import Column, Integer, String
from app.database import Base


class Genero(Base):
    __tablename__ = "generos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String, nullable=False)
    tmdb_id = Column(Integer, unique=True, index=True)
