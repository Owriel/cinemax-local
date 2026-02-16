"""
Router de películas.
Endpoints para listar, filtrar y obtener detalles de películas.
"""
from fastapi import APIRouter

router = APIRouter()

# TODO: Implementar endpoints en el Prompt 2-3
# GET /                → Lista paginada con filtros
# GET /{id}            → Detalle completo
# GET /{id}/similares  → Recomendaciones de TMDB
# GET /destacada       → Película aleatoria para el Hero Banner
# GET /por-genero      → Agrupadas por género (para carruseles)
