"""
Servicio de matching (emparejamiento).
Algoritmo para emparejar nombres de archivo/carpeta con resultados de TMDB.
Usa el título limpio + año para encontrar el mejor resultado.
"""
import logging
from difflib import SequenceMatcher
from typing import Optional, Dict, List, Tuple

from app.services.tmdb_client import tmdb
from app.utils.parseo_nombre import InfoParseada

logger = logging.getLogger(__name__)


def _similitud(a: str, b: str) -> float:
    """Calcula la similitud entre dos strings (0.0 a 1.0)."""
    a = a.lower().strip()
    b = b.lower().strip()
    if a == b:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()


def _puntuar_resultado(info: InfoParseada, resultado: Dict, es_serie: bool = False) -> float:
    """
    Puntúa un resultado de TMDB contra la información parseada.
    Mayor puntuación = mejor match.

    Criterios:
    - Similitud del título (peso principal)
    - Coincidencia de año (bonus)
    - Popularidad en TMDB (desempate)
    """
    puntuacion = 0.0

    # Título: comparar con título local y título original de TMDB
    titulo_local = info.titulo.lower()

    if es_serie:
        titulo_tmdb = resultado.get("name", "").lower()
        titulo_original = resultado.get("original_name", "").lower()
    else:
        titulo_tmdb = resultado.get("title", "").lower()
        titulo_original = resultado.get("original_title", "").lower()

    # Mejor similitud entre título traducido y original
    sim_titulo = max(
        _similitud(titulo_local, titulo_tmdb),
        _similitud(titulo_local, titulo_original),
    )
    puntuacion += sim_titulo * 70  # Hasta 70 puntos por similitud de título

    # Año: bonus si coincide
    if info.anio:
        if es_serie:
            fecha = resultado.get("first_air_date", "")
        else:
            fecha = resultado.get("release_date", "")

        if fecha and len(fecha) >= 4:
            anio_tmdb = int(fecha[:4])
            if anio_tmdb == info.anio:
                puntuacion += 20  # Match exacto de año
            elif abs(anio_tmdb - info.anio) == 1:
                puntuacion += 10  # Un año de diferencia (puede pasar)

    # Popularidad: pequeño bonus para desempate
    popularidad = resultado.get("popularity", 0)
    puntuacion += min(popularidad / 100, 10)  # Hasta 10 puntos extra

    return puntuacion


async def buscar_mejor_match_pelicula(info: InfoParseada) -> Optional[Dict]:
    """
    Busca la mejor coincidencia en TMDB para una película.

    Args:
        info: InfoParseada con título y año extraídos del nombre de archivo.

    Returns:
        Dict con los datos de TMDB del mejor resultado, o None.
    """
    if not info.titulo:
        return None

    # Buscar con año primero (más preciso)
    resultados = await tmdb.buscar_pelicula(info.titulo, info.anio)

    # Si no hay resultados con año, intentar sin año
    if not resultados and info.anio:
        logger.info(f"Sin resultados con año para '{info.titulo}', reintentando sin año...")
        resultados = await tmdb.buscar_pelicula(info.titulo)

    if not resultados:
        logger.warning(f"Sin resultados en TMDB para: '{info.titulo}'")
        return None

    # Puntuar cada resultado
    puntuados: List[Tuple[float, Dict]] = []
    for resultado in resultados[:10]:  # Solo evaluar los 10 primeros
        puntuacion = _puntuar_resultado(info, resultado, es_serie=False)
        puntuados.append((puntuacion, resultado))

    # Ordenar por puntuación descendente
    puntuados.sort(key=lambda x: x[0], reverse=True)

    mejor_puntuacion, mejor_resultado = puntuados[0]

    # Umbral mínimo de confianza
    if mejor_puntuacion < 30:
        logger.warning(
            f"Match dudoso para '{info.titulo}': "
            f"'{mejor_resultado.get('title', '')}' (puntuación: {mejor_puntuacion:.1f})"
        )
        return None

    logger.info(
        f"Match: '{info.titulo}' → '{mejor_resultado.get('title', '')}' "
        f"(TMDB ID: {mejor_resultado.get('id')}, puntuación: {mejor_puntuacion:.1f})"
    )

    return mejor_resultado


async def buscar_mejor_match_serie(info: InfoParseada) -> Optional[Dict]:
    """
    Busca la mejor coincidencia en TMDB para una serie.

    Args:
        info: InfoParseada con título extraído.

    Returns:
        Dict con los datos de TMDB del mejor resultado, o None.
    """
    if not info.titulo:
        return None

    resultados = await tmdb.buscar_serie(info.titulo, info.anio)

    if not resultados and info.anio:
        resultados = await tmdb.buscar_serie(info.titulo)

    if not resultados:
        logger.warning(f"Sin resultados en TMDB para serie: '{info.titulo}'")
        return None

    puntuados: List[Tuple[float, Dict]] = []
    for resultado in resultados[:10]:
        puntuacion = _puntuar_resultado(info, resultado, es_serie=True)
        puntuados.append((puntuacion, resultado))

    puntuados.sort(key=lambda x: x[0], reverse=True)
    mejor_puntuacion, mejor_resultado = puntuados[0]

    if mejor_puntuacion < 30:
        logger.warning(
            f"Match dudoso para serie '{info.titulo}': "
            f"'{mejor_resultado.get('name', '')}' (puntuación: {mejor_puntuacion:.1f})"
        )
        return None

    logger.info(
        f"Match serie: '{info.titulo}' → '{mejor_resultado.get('name', '')}' "
        f"(TMDB ID: {mejor_resultado.get('id')}, puntuación: {mejor_puntuacion:.1f})"
    )

    return mejor_resultado


async def enriquecer_pelicula(tmdb_id: int) -> Optional[Dict]:
    """
    Obtiene todos los datos enriquecidos de TMDB para una película:
    detalles, créditos, recomendaciones e imágenes descargadas.

    Returns:
        Dict con toda la metadata lista para guardar en BD.
    """
    detalles = await tmdb.obtener_pelicula(tmdb_id)
    if not detalles:
        return None

    creditos = await tmdb.obtener_creditos_pelicula(tmdb_id)
    recomendaciones = await tmdb.obtener_recomendaciones_pelicula(tmdb_id)

    # Descargar imágenes al caché
    await tmdb.descargar_poster_y_fondo(
        detalles.get("poster_path", ""),
        detalles.get("backdrop_path", ""),
    )

    return {
        "detalles": detalles,
        "creditos": creditos,
        "recomendaciones": recomendaciones,
    }


async def enriquecer_serie(tmdb_id: int) -> Optional[Dict]:
    """
    Obtiene todos los datos enriquecidos de TMDB para una serie.
    """
    detalles = await tmdb.obtener_serie(tmdb_id)
    if not detalles:
        return None

    creditos = await tmdb.obtener_creditos_serie(tmdb_id)
    recomendaciones = await tmdb.obtener_recomendaciones_serie(tmdb_id)

    await tmdb.descargar_poster_y_fondo(
        detalles.get("poster_path", ""),
        detalles.get("backdrop_path", ""),
    )

    return {
        "detalles": detalles,
        "creditos": creditos,
        "recomendaciones": recomendaciones,
    }
