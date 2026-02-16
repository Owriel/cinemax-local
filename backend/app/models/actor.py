"""Modelo de actores."""
from sqlalchemy import Column, Integer, String
from app.database import Base


class Actor(Base):
    __tablename__ = "actores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String, nullable=False)
    foto_path = Column(String, nullable=True)
    tmdb_id = Column(Integer, unique=True, index=True)
