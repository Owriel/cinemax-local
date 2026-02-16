"""Esquemas compartidos."""
from pydantic import BaseModel
from typing import Optional, List


class GeneroSchema(BaseModel):
    id: int
    nombre: str
    tmdb_id: Optional[int] = None

    class Config:
        from_attributes = True


class ActorSchema(BaseModel):
    id: int
    nombre: str
    foto_path: Optional[str] = None
    personaje: Optional[str] = None

    class Config:
        from_attributes = True


class RespuestaPaginada(BaseModel):
    """Respuesta genérica con paginación."""
    total: int
    pagina: int
    por_pagina: int
    resultados: List = []
