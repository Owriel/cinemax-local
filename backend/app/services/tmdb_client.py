"""
Cliente para la API de TMDB (The Movie Database).
Descarga pósters, sinopsis, cast, géneros, recomendaciones.

Docs: https://developer.themoviedb.org/reference
"""
import httpx
import os
import logging
import aiofiles
from typing import Optional, Dict, List, Any

from app.config import config

logger = logging.getLogger(__name__)

# Directorio para caché de imágenes
CACHE_IMG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "cache", "imagenes")


class TMDBClient:
    """Cliente async para la API de TMDB v3."""

    def __init__(self):
        self.api_key = config.tmdb_api_key
        self.base_url = config.tmdb_base_url
        self.img_url = config.tmdb_imagen_url
        self.idioma = config.tmdb_idioma
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Obtiene o crea el cliente HTTP."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                params={"api_key": self.api_key, "language": self.idioma},
                timeout=15.0,
            )
        return self._client

    async def cerrar(self):
        """Cierra el cliente HTTP."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def _get(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Hace una petición GET a la API de TMDB."""
        client = await self._get_client()
        try:
            response = await client.get(endpoint, params=params or {})
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"TMDB error {e.response.status_code}: {endpoint}")
            return None
        except httpx.RequestError as e:
            logger.error(f"TMDB conexión fallida: {e}")
            return None

    # ─── PELÍCULAS ────────────────────────────────────────────

    async def buscar_pelicula(self, titulo: str, anio: Optional[int] = None) -> List[Dict]:
        """
        Busca películas por título en TMDB.

        Args:
            titulo: Nombre de la película.
            anio: Año de estreno (opcional, mejora la precisión).

        Returns:
            Lista de resultados con id, title, release_date, poster_path, etc.
        """
        params = {"query": titulo}
        if anio:
            params["year"] = anio

        data = await self._get("/search/movie", params)
        if not data:
            return []

        return data.get("results", [])

    async def obtener_pelicula(self, tmdb_id: int) -> Optional[Dict]:
        """Obtiene los detalles completos de una película por su ID de TMDB."""
        return await self._get(f"/movie/{tmdb_id}")

    async def obtener_creditos_pelicula(self, tmdb_id: int) -> List[Dict]:
        """
        Obtiene el cast principal de una película.
        Devuelve los primeros 15 actores.
        """
        data = await self._get(f"/movie/{tmdb_id}/credits")
        if not data:
            return []
        return data.get("cast", [])[:15]

    async def obtener_recomendaciones_pelicula(self, tmdb_id: int) -> List[Dict]:
        """Obtiene películas similares/recomendadas."""
        data = await self._get(f"/movie/{tmdb_id}/recommendations")
        if not data:
            return []
        return data.get("results", [])[:12]

    # ─── SERIES ───────────────────────────────────────────────

    async def buscar_serie(self, titulo: str, anio: Optional[int] = None) -> List[Dict]:
        """Busca series por título en TMDB."""
        params = {"query": titulo}
        if anio:
            params["first_air_date_year"] = anio

        data = await self._get("/search/tv", params)
        if not data:
            return []

        return data.get("results", [])

    async def obtener_serie(self, tmdb_id: int) -> Optional[Dict]:
        """Obtiene los detalles completos de una serie."""
        return await self._get(f"/tv/{tmdb_id}")

    async def obtener_temporada(self, tmdb_id: int, num_temporada: int) -> Optional[Dict]:
        """Obtiene los detalles de una temporada específica."""
        return await self._get(f"/tv/{tmdb_id}/season/{num_temporada}")

    async def obtener_creditos_serie(self, tmdb_id: int) -> List[Dict]:
        """Obtiene el cast principal de una serie."""
        data = await self._get(f"/tv/{tmdb_id}/credits")
        if not data:
            return []
        return data.get("cast", [])[:15]

    async def obtener_recomendaciones_serie(self, tmdb_id: int) -> List[Dict]:
        """Obtiene series similares/recomendadas."""
        data = await self._get(f"/tv/{tmdb_id}/recommendations")
        if not data:
            return []
        return data.get("results", [])[:12]

    # ─── GÉNEROS ──────────────────────────────────────────────

    async def obtener_generos_peliculas(self) -> List[Dict]:
        """Obtiene la lista completa de géneros de películas."""
        data = await self._get("/genre/movie/list")
        if not data:
            return []
        return data.get("genres", [])

    async def obtener_generos_series(self) -> List[Dict]:
        """Obtiene la lista completa de géneros de series."""
        data = await self._get("/genre/tv/list")
        if not data:
            return []
        return data.get("genres", [])

    # ─── IMÁGENES ─────────────────────────────────────────────

    def url_imagen(self, path: str, tamanio: str = "w500") -> str:
        """Genera la URL completa de una imagen de TMDB."""
        if not path:
            return ""
        return f"{self.img_url}/{tamanio}{path}"

    async def descargar_imagen(self, path: str, tamanio: str = "w500") -> Optional[str]:
        """
        Descarga una imagen de TMDB y la guarda en caché local.

        Args:
            path: Path relativo de TMDB (ej: /abc123.jpg)
            tamanio: Tamaño de imagen (w185, w342, w500, w780, original)

        Returns:
            Ruta local de la imagen guardada, o None si falla.
        """
        if not path:
            return None

        # Crear directorio de caché si no existe
        subdir = os.path.join(CACHE_IMG_DIR, tamanio)
        os.makedirs(subdir, exist_ok=True)

        # Nombre del archivo local
        nombre_archivo = path.lstrip('/')
        ruta_local = os.path.join(subdir, nombre_archivo)

        # Si ya existe en caché, no descargar de nuevo
        if os.path.isfile(ruta_local):
            return ruta_local

        # Descargar
        url = self.url_imagen(path, tamanio)
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(url)
                response.raise_for_status()

                async with aiofiles.open(ruta_local, 'wb') as f:
                    await f.write(response.content)

                logger.info(f"Imagen descargada: {nombre_archivo} ({tamanio})")
                return ruta_local

        except Exception as e:
            logger.error(f"Error descargando imagen {path}: {e}")
            return None

    async def descargar_poster_y_fondo(self, poster_path: str, backdrop_path: str) -> Dict[str, Optional[str]]:
        """
        Descarga tanto el póster como el fondo de una película/serie.

        Returns:
            Dict con 'poster' y 'backdrop' como rutas locales.
        """
        poster = await self.descargar_imagen(poster_path, "w500")
        backdrop = await self.descargar_imagen(backdrop_path, "w1280")
        return {"poster": poster, "backdrop": backdrop}

    # ─── VERIFICACIÓN ─────────────────────────────────────────

    async def verificar_conexion(self) -> bool:
        """Verifica si la API key de TMDB es válida."""
        data = await self._get("/configuration")
        return data is not None


# Instancia global del cliente
tmdb = TMDBClient()
