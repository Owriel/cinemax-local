"""
Configuración central de la aplicación.
Carga las variables desde el archivo .env
"""
from pydantic_settings import BaseSettings
from typing import List


class Configuracion(BaseSettings):
    # TMDB
    tmdb_api_key: str = ""
    tmdb_access_token: str = ""
    tmdb_idioma: str = "es-ES"
    tmdb_base_url: str = "https://api.themoviedb.org/3"
    tmdb_imagen_url: str = "https://image.tmdb.org/t/p"

    # Rutas de contenido (legacy — ahora se gestionan desde la BD)
    ruta_peliculas: str = ""
    ruta_series: str = ""

    # Extensiones de video
    extensiones_video: str = ".mkv,.mp4,.avi,.mov,.wmv,.flv,.m4v,.ts"

    # Servidor
    puerto: int = 8000

    # FFprobe
    ffprobe_path: str = "ffprobe"

    # Base de datos
    database_url: str = "sqlite+aiosqlite:///./data/cinemax.db"

    @property
    def extensiones_lista(self) -> List[str]:
        return [ext.strip() for ext in self.extensiones_video.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


config = Configuracion()
