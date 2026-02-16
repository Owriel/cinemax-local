"""
Servicio de escaneo de archivos.
Orquesta: recorrido de carpetas → parseo de nombres → FFprobe → TMDB → BD.
Soporta escaneo incremental (no reprocesa archivos ya conocidos).
"""
import os
import logging
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import config
from app.models.pelicula import Pelicula, PeliculaGenero, PeliculaActor
from app.models.serie import Serie, SerieGenero, SerieActor, Episodio
from app.models.genero import Genero
from app.models.actor import Actor
from app.models.ruta_escaneo import RutaEscaneo
from app.utils.parseo_nombre import parsear_nombre, detectar_tipo_carpeta, InfoParseada
from app.services.ffprobe_service import obtener_info as ffprobe_info
from app.services.matching import (
    buscar_mejor_match_pelicula,
    buscar_mejor_match_serie,
    enriquecer_pelicula,
    enriquecer_serie,
)

logger = logging.getLogger(__name__)


class EstadoEscaneo:
    """Estado del escaneo en curso, consultable desde la API."""

    def __init__(self):
        self.en_curso: bool = False
        self.progreso: int = 0
        self.total: int = 0
        self.fase: str = ""  # "descubriendo", "analizando", "enriqueciendo"
        self.archivo_actual: str = ""
        self.peliculas_nuevas: int = 0
        self.series_nuevas: int = 0
        self.errores: List[str] = []
        self.inicio: Optional[datetime] = None

    def to_dict(self) -> Dict:
        return {
            "en_curso": self.en_curso,
            "progreso": self.progreso,
            "total": self.total,
            "fase": self.fase,
            "archivo_actual": self.archivo_actual,
            "peliculas_nuevas": self.peliculas_nuevas,
            "series_nuevas": self.series_nuevas,
            "errores": self.errores[-10:],  # Últimos 10 errores
            "porcentaje": round((self.progreso / self.total * 100) if self.total > 0 else 0, 1),
        }


# Estado global del escaneo
estado_escaneo = EstadoEscaneo()


def _buscar_archivos_video(ruta: str) -> List[str]:
    """
    Busca recursivamente todos los archivos de video en una ruta.
    Devuelve lista de rutas absolutas.
    """
    archivos = []
    extensiones = set(config.extensiones_lista)

    try:
        for raiz, dirs, ficheros in os.walk(ruta):
            # Ignorar carpetas ocultas y de sistema
            dirs[:] = [d for d in dirs if not d.startswith('.') and d.lower() not in (
                'extras', 'featurettes', 'behind the scenes', 'sample', 'subs', 'subtitles'
            )]

            for nombre in ficheros:
                ext = os.path.splitext(nombre)[1].lower()
                if ext in extensiones:
                    ruta_completa = os.path.join(raiz, nombre)
                    # Ignorar archivos muy pequeños (< 50MB, probablemente samples)
                    try:
                        if os.path.getsize(ruta_completa) > 50 * 1024 * 1024:
                            archivos.append(ruta_completa)
                    except OSError:
                        pass
    except PermissionError:
        logger.warning(f"Sin permisos para acceder a: {ruta}")
    except Exception as e:
        logger.error(f"Error recorriendo {ruta}: {e}")

    return archivos


async def _obtener_o_crear_genero(session: AsyncSession, tmdb_id: int, nombre: str) -> Genero:
    """Busca un género en la BD o lo crea si no existe."""
    result = await session.execute(
        select(Genero).where(Genero.tmdb_id == tmdb_id)
    )
    genero = result.scalar_one_or_none()

    if not genero:
        genero = Genero(tmdb_id=tmdb_id, nombre=nombre)
        session.add(genero)
        await session.flush()

    return genero


async def _obtener_o_crear_actor(
    session: AsyncSession, tmdb_id: int, nombre: str, foto_path: Optional[str] = None
) -> Actor:
    """Busca un actor en la BD o lo crea si no existe."""
    result = await session.execute(
        select(Actor).where(Actor.tmdb_id == tmdb_id)
    )
    actor = result.scalar_one_or_none()

    if not actor:
        actor = Actor(tmdb_id=tmdb_id, nombre=nombre, foto_path=foto_path)
        session.add(actor)
        await session.flush()

    return actor


async def _guardar_pelicula(
    session: AsyncSession,
    ruta_archivo: str,
    info: InfoParseada,
    datos_tmdb: Optional[Dict],
    info_tecnica: Optional[Dict],
) -> Optional[Pelicula]:
    """Crea o actualiza una película en la base de datos."""

    # Verificar si ya existe
    result = await session.execute(
        select(Pelicula).where(Pelicula.ruta_archivo == ruta_archivo)
    )
    pelicula = result.scalar_one_or_none()
    if pelicula:
        return pelicula  # Ya escaneada

    pelicula = Pelicula(
        ruta_archivo=ruta_archivo,
        titulo=info.titulo,
        resolucion=info.resolucion,
        fecha_escaneo=datetime.utcnow(),
    )

    # Datos técnicos de FFprobe
    if info_tecnica:
        pelicula.formato = info_tecnica.formato
        pelicula.resolucion = info_tecnica.resolucion or info.resolucion
        pelicula.duracion_minutos = info_tecnica.duracion_minutos
        pelicula.tamanio_gb = info_tecnica.tamanio_gb
        pelicula.codec_video = info_tecnica.codec_video
        pelicula.codec_audio = info_tecnica.codec_audio

    # Datos de TMDB
    if datos_tmdb:
        detalles = datos_tmdb.get("detalles", {})
        pelicula.tmdb_id = detalles.get("id")
        pelicula.titulo = detalles.get("title", info.titulo)
        pelicula.titulo_original = detalles.get("original_title")
        pelicula.sinopsis = detalles.get("overview")
        pelicula.poster_path = detalles.get("poster_path")
        pelicula.backdrop_path = detalles.get("backdrop_path")
        pelicula.valoracion = detalles.get("vote_average")

        fecha = detalles.get("release_date", "")
        if fecha and len(fecha) >= 4:
            pelicula.anio = int(fecha[:4])
        else:
            pelicula.anio = info.anio

        session.add(pelicula)
        await session.flush()

        # Géneros
        for gen in detalles.get("genres", []):
            genero = await _obtener_o_crear_genero(session, gen["id"], gen["name"])
            rel = PeliculaGenero(pelicula_id=pelicula.id, genero_id=genero.id)
            session.add(rel)

        # Actores
        for act in datos_tmdb.get("creditos", []):
            actor = await _obtener_o_crear_actor(
                session, act["id"], act["name"], act.get("profile_path")
            )
            rel = PeliculaActor(
                pelicula_id=pelicula.id,
                actor_id=actor.id,
                personaje=act.get("character"),
            )
            session.add(rel)
    else:
        pelicula.anio = info.anio
        session.add(pelicula)

    await session.flush()
    return pelicula


async def _guardar_serie(
    session: AsyncSession,
    ruta_carpeta: str,
    info: InfoParseada,
    datos_tmdb: Optional[Dict],
    episodios_archivos: List[str],
) -> Optional[Serie]:
    """Crea o actualiza una serie en la base de datos."""

    result = await session.execute(
        select(Serie).where(Serie.ruta_carpeta == ruta_carpeta)
    )
    serie = result.scalar_one_or_none()
    if serie:
        return serie

    serie = Serie(
        ruta_carpeta=ruta_carpeta,
        titulo=info.titulo,
        fecha_escaneo=datetime.utcnow(),
    )

    if datos_tmdb:
        detalles = datos_tmdb.get("detalles", {})
        serie.tmdb_id = detalles.get("id")
        serie.titulo = detalles.get("name", info.titulo)
        serie.titulo_original = detalles.get("original_name")
        serie.sinopsis = detalles.get("overview")
        serie.poster_path = detalles.get("poster_path")
        serie.backdrop_path = detalles.get("backdrop_path")
        serie.valoracion = detalles.get("vote_average")
        serie.num_temporadas = detalles.get("number_of_seasons")
        serie.num_episodios = detalles.get("number_of_episodes")

        fecha = detalles.get("first_air_date", "")
        if fecha and len(fecha) >= 4:
            serie.anio_inicio = int(fecha[:4])

        session.add(serie)
        await session.flush()

        # Géneros
        for gen in detalles.get("genres", []):
            genero = await _obtener_o_crear_genero(session, gen["id"], gen["name"])
            rel = SerieGenero(serie_id=serie.id, genero_id=genero.id)
            session.add(rel)

        # Actores
        for act in datos_tmdb.get("creditos", []):
            actor = await _obtener_o_crear_actor(
                session, act["id"], act["name"], act.get("profile_path")
            )
            rel = SerieActor(
                serie_id=serie.id,
                actor_id=actor.id,
                personaje=act.get("character"),
            )
            session.add(rel)
    else:
        serie.anio_inicio = info.anio
        session.add(serie)

    await session.flush()

    # Guardar episodios individuales
    for ruta_ep in episodios_archivos:
        nombre_ep = os.path.basename(ruta_ep)
        info_ep = parsear_nombre(nombre_ep)

        # Verificar que no exista ya
        result = await session.execute(
            select(Episodio).where(Episodio.ruta_archivo == ruta_ep)
        )
        if result.scalar_one_or_none():
            continue

        episodio = Episodio(
            serie_id=serie.id,
            temporada=info_ep.temporada or 1,
            numero=info_ep.episodio or 0,
            titulo=info_ep.titulo,
            ruta_archivo=ruta_ep,
            formato=os.path.splitext(ruta_ep)[1].lstrip('.').lower(),
            resolucion=info_ep.resolucion,
        )

        # FFprobe para duración del episodio
        info_tec = await ffprobe_info(ruta_ep)
        if info_tec:
            episodio.duracion_minutos = info_tec.duracion_minutos
            episodio.resolucion = info_tec.resolucion or info_ep.resolucion

        session.add(episodio)

    await session.flush()
    return serie


async def escanear_ruta(session: AsyncSession, ruta_escaneo: RutaEscaneo):
    """
    Escanea una ruta completa: detecta tipo, busca archivos, enriquece y guarda.
    """
    ruta = ruta_escaneo.ruta

    if not os.path.isdir(ruta):
        estado_escaneo.errores.append(f"Ruta no encontrada: {ruta}")
        return

    # Detectar tipo de contenido
    tipo = ruta_escaneo.tipo
    if tipo == "auto":
        tipo = detectar_tipo_carpeta(ruta)
        logger.info(f"Tipo detectado para '{ruta}': {tipo}")

    # Buscar archivos de video
    estado_escaneo.fase = "descubriendo"
    archivos = _buscar_archivos_video(ruta)
    ruta_escaneo.archivos_encontrados = len(archivos)
    estado_escaneo.total += len(archivos)

    logger.info(f"Encontrados {len(archivos)} archivos de video en: {ruta}")

    if tipo in ("peliculas", "mixto"):
        await _escanear_peliculas(session, ruta, archivos)

    if tipo in ("series", "mixto"):
        await _escanear_series(session, ruta, archivos)

    ruta_escaneo.ultimo_escaneo = datetime.utcnow()


async def _escanear_peliculas(session: AsyncSession, ruta_base: str, archivos: List[str]):
    """Procesa archivos como películas individuales."""
    estado_escaneo.fase = "analizando películas"

    for ruta_archivo in archivos:
        estado_escaneo.progreso += 1
        estado_escaneo.archivo_actual = os.path.basename(ruta_archivo)

        # Verificar si ya existe en la BD
        result = await session.execute(
            select(Pelicula).where(Pelicula.ruta_archivo == ruta_archivo)
        )
        if result.scalar_one_or_none():
            continue

        # Usar nombre de carpeta padre si existe, si no el nombre del archivo
        carpeta_padre = os.path.basename(os.path.dirname(ruta_archivo))
        nombre_a_parsear = carpeta_padre if carpeta_padre != os.path.basename(ruta_base) else os.path.basename(ruta_archivo)

        info = parsear_nombre(nombre_a_parsear)

        # Si el parser detectó que es una serie, saltarla
        if info.es_serie:
            continue

        logger.info(f"Procesando película: '{info.titulo}' ({info.anio or '?'})")

        # FFprobe
        info_tecnica = await ffprobe_info(ruta_archivo)

        # TMDB matching + enriquecimiento
        datos_tmdb = None
        try:
            match = await buscar_mejor_match_pelicula(info)
            if match:
                datos_tmdb = await enriquecer_pelicula(match["id"])
        except Exception as e:
            logger.error(f"Error TMDB para '{info.titulo}': {e}")
            estado_escaneo.errores.append(f"TMDB error: {info.titulo} - {str(e)}")

        # Guardar en BD
        try:
            pelicula = await _guardar_pelicula(session, ruta_archivo, info, datos_tmdb, info_tecnica)
            if pelicula:
                estado_escaneo.peliculas_nuevas += 1
                await session.commit()
        except Exception as e:
            logger.error(f"Error guardando película '{info.titulo}': {e}")
            estado_escaneo.errores.append(f"BD error: {info.titulo} - {str(e)}")
            await session.rollback()

        # Pausa entre llamadas TMDB para no saturar la API
        await asyncio.sleep(0.3)


async def _escanear_series(session: AsyncSession, ruta_base: str, archivos: List[str]):
    """Procesa archivos agrupándolos como series."""
    estado_escaneo.fase = "analizando series"

    # Agrupar archivos por carpeta padre (cada serie es una carpeta)
    series_carpetas: Dict[str, List[str]] = {}
    for ruta_archivo in archivos:
        info_temp = parsear_nombre(os.path.basename(ruta_archivo))
        if not info_temp.es_serie:
            continue

        # La carpeta de la serie es la carpeta padre (o la del abuelo si hay carpetas de temporada)
        carpeta = os.path.dirname(ruta_archivo)
        nombre_carpeta = os.path.basename(carpeta)

        # Si la carpeta es "Temporada X" o "Season X", subir un nivel
        import re
        if re.search(r'(?i)(temporada|season)\s*\d', nombre_carpeta):
            carpeta = os.path.dirname(carpeta)

        if carpeta not in series_carpetas:
            series_carpetas[carpeta] = []
        series_carpetas[carpeta].append(ruta_archivo)

    # Procesar cada serie
    for carpeta_serie, episodios in series_carpetas.items():
        nombre_serie = os.path.basename(carpeta_serie)
        info = parsear_nombre(nombre_serie)
        info.es_serie = True

        estado_escaneo.archivo_actual = nombre_serie
        logger.info(f"Procesando serie: '{info.titulo}' ({len(episodios)} episodios)")

        # TMDB
        datos_tmdb = None
        try:
            match = await buscar_mejor_match_serie(info)
            if match:
                datos_tmdb = await enriquecer_serie(match["id"])
        except Exception as e:
            logger.error(f"Error TMDB para serie '{info.titulo}': {e}")
            estado_escaneo.errores.append(f"TMDB error serie: {info.titulo} - {str(e)}")

        # Guardar
        try:
            serie = await _guardar_serie(session, carpeta_serie, info, datos_tmdb, episodios)
            if serie:
                estado_escaneo.series_nuevas += 1
                await session.commit()
        except Exception as e:
            logger.error(f"Error guardando serie '{info.titulo}': {e}")
            estado_escaneo.errores.append(f"BD error serie: {info.titulo} - {str(e)}")
            await session.rollback()

        await asyncio.sleep(0.3)


async def iniciar_escaneo_completo(session: AsyncSession):
    """
    Escanea todas las rutas activas configuradas en la BD.
    Se ejecuta en background.
    """
    if estado_escaneo.en_curso:
        logger.warning("Ya hay un escaneo en curso")
        return

    # Reset estado
    estado_escaneo.en_curso = True
    estado_escaneo.progreso = 0
    estado_escaneo.total = 0
    estado_escaneo.fase = "iniciando"
    estado_escaneo.archivo_actual = ""
    estado_escaneo.peliculas_nuevas = 0
    estado_escaneo.series_nuevas = 0
    estado_escaneo.errores = []
    estado_escaneo.inicio = datetime.utcnow()

    try:
        # Obtener rutas activas
        result = await session.execute(
            select(RutaEscaneo).where(RutaEscaneo.activa == True)
        )
        rutas = result.scalars().all()

        if not rutas:
            estado_escaneo.errores.append("No hay rutas de escaneo configuradas")
            return

        logger.info(f"Iniciando escaneo de {len(rutas)} rutas")

        for ruta in rutas:
            await escanear_ruta(session, ruta)

        await session.commit()
        estado_escaneo.fase = "completado"
        logger.info(
            f"Escaneo completado: {estado_escaneo.peliculas_nuevas} películas, "
            f"{estado_escaneo.series_nuevas} series"
        )

    except Exception as e:
        logger.error(f"Error durante el escaneo: {e}")
        estado_escaneo.errores.append(f"Error general: {str(e)}")
        await session.rollback()

    finally:
        estado_escaneo.en_curso = False
