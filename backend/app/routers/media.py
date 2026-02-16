"""
Router unificado de Media (/api/media).
Combina películas y series en endpoints unificados para el frontend.

Endpoints:
  GET /hero          → Película/serie destacada para el Hero Banner
  GET /carousels     → Contenido agrupado por categorías (carruseles)
  GET /search        → Búsqueda y filtros avanzados
  GET /{id}          → Detalle completo de una película o serie
  GET /{id}/similar  → Similares de TMDB con flag de disponibilidad local
"""
import random
import logging
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import obtener_sesion
from app.models.pelicula import Pelicula, PeliculaGenero, PeliculaActor
from app.models.serie import Serie, SerieGenero, SerieActor, Episodio
from app.models.genero import Genero
from app.models.actor import Actor
from app.schemas.media import (
    MediaResumen, MediaHero, MediaDetalle,
    MediaSimilar, CarruselCategoria,
)
from app.services.tmdb_client import tmdb

logger = logging.getLogger(__name__)
router = APIRouter()


# ─── Helpers: convertir modelos a schemas ─────────────────

def _pelicula_a_resumen(p: Pelicula) -> MediaResumen:
    """Convierte un modelo Pelicula a MediaResumen."""
    return MediaResumen(
        id=p.id,
        tipo="pelicula",
        titulo=p.titulo,
        titulo_original=p.titulo_original,
        anio=p.anio,
        poster_path=p.poster_path,
        backdrop_path=p.backdrop_path,
        resolucion=p.resolucion,
        valoracion=p.valoracion,
        sinopsis=p.sinopsis,
        generos=[{"id": g.id, "nombre": g.nombre, "tmdb_id": g.tmdb_id} for g in p.generos],
    )


def _serie_a_resumen(s: Serie) -> MediaResumen:
    """Convierte un modelo Serie a MediaResumen."""
    return MediaResumen(
        id=s.id,
        tipo="serie",
        titulo=s.titulo,
        titulo_original=s.titulo_original,
        anio=s.anio_inicio,
        poster_path=s.poster_path,
        backdrop_path=s.backdrop_path,
        resolucion=None,  # Las series no tienen una resolución única
        valoracion=s.valoracion,
        sinopsis=s.sinopsis,
        generos=[{"id": g.id, "nombre": g.nombre, "tmdb_id": g.tmdb_id} for g in s.generos],
    )


def _actor_con_personaje(actor: Actor, modelo_rel, item_id: int, campo_id: str) -> dict:
    """Busca el personaje de un actor en la tabla de relación."""
    return {
        "id": actor.id,
        "nombre": actor.nombre,
        "foto_path": actor.foto_path,
        "personaje": None,  # Se rellena en la query específica
    }


# ═══════════════════════════════════════════════════════════
# 1. GET /hero — Película/serie destacada para el Hero Banner
# ═══════════════════════════════════════════════════════════

@router.get("/hero", response_model=MediaHero)
async def obtener_hero(session: AsyncSession = Depends(obtener_sesion)):
    """
    Devuelve 1 película aleatoria de alta calidad (4K o 1080p con buena
    valoración) para el banner principal. Prioriza contenido con backdrop.
    """
    # Buscar películas con backdrop y buena calidad
    query = (
        select(Pelicula)
        .where(
            and_(
                Pelicula.backdrop_path.isnot(None),
                Pelicula.backdrop_path != "",
                or_(
                    Pelicula.resolucion == "4K",
                    Pelicula.resolucion == "1080p",
                ),
            )
        )
        .order_by(desc(Pelicula.valoracion))
        .limit(20)
    )
    result = await session.execute(query)
    candidatas = result.scalars().all()

    # Si no hay candidatas con backdrop, buscar cualquiera
    if not candidatas:
        query = select(Pelicula).order_by(desc(Pelicula.valoracion)).limit(20)
        result = await session.execute(query)
        candidatas = result.scalars().all()

    # Si tampoco hay películas, intentar con series
    if not candidatas:
        query = (
            select(Serie)
            .where(Serie.backdrop_path.isnot(None))
            .order_by(desc(Serie.valoracion))
            .limit(10)
        )
        result = await session.execute(query)
        series = result.scalars().all()
        if series:
            s = random.choice(series)
            return MediaHero(
                id=s.id,
                tipo="serie",
                titulo=s.titulo,
                titulo_original=s.titulo_original,
                anio=s.anio_inicio,
                poster_path=s.poster_path,
                backdrop_path=s.backdrop_path,
                resolucion=None,
                valoracion=s.valoracion,
                sinopsis=s.sinopsis,
                generos=[{"id": g.id, "nombre": g.nombre, "tmdb_id": g.tmdb_id} for g in s.generos],
                num_temporadas=s.num_temporadas,
            )
        raise HTTPException(status_code=404, detail="No hay contenido disponible para el Hero Banner")

    # Elegir aleatoriamente entre las top 20
    p = random.choice(candidatas)
    return MediaHero(
        id=p.id,
        tipo="pelicula",
        titulo=p.titulo,
        titulo_original=p.titulo_original,
        anio=p.anio,
        poster_path=p.poster_path,
        backdrop_path=p.backdrop_path,
        resolucion=p.resolucion,
        valoracion=p.valoracion,
        sinopsis=p.sinopsis,
        generos=[{"id": g.id, "nombre": g.nombre, "tmdb_id": g.tmdb_id} for g in p.generos],
        duracion_minutos=p.duracion_minutos,
        codec_video=p.codec_video,
    )


# ═══════════════════════════════════════════════════════════
# 2. GET /carousels — Contenido agrupado por categorías
# ═══════════════════════════════════════════════════════════

@router.get("/carousels", response_model=List[CarruselCategoria])
async def obtener_carruseles(session: AsyncSession = Depends(obtener_sesion)):
    """
    Devuelve películas y series agrupadas en carruseles por categoría:
    - Recién añadidas
    - Obras maestras en 4K
    - Series
    - Por cada género que tenga contenido
    """
    carruseles: List[CarruselCategoria] = []

    # ─── Carrusel 1: Recién añadidas ────────────────────
    query = select(Pelicula).order_by(desc(Pelicula.fecha_escaneo)).limit(20)
    result = await session.execute(query)
    recientes_pelis = result.scalars().all()

    query = select(Serie).order_by(desc(Serie.fecha_escaneo)).limit(10)
    result = await session.execute(query)
    recientes_series = result.scalars().all()

    items_recientes = [_pelicula_a_resumen(p) for p in recientes_pelis]
    items_recientes += [_serie_a_resumen(s) for s in recientes_series]
    # Mezclar y limitar
    items_recientes.sort(key=lambda x: x.valoracion or 0, reverse=True)

    if items_recientes:
        carruseles.append(CarruselCategoria(
            titulo="Recién añadidas",
            slug="recientes",
            items=items_recientes[:20],
        ))

    # ─── Carrusel 2: Obras maestras en 4K ───────────────
    query = (
        select(Pelicula)
        .where(
            and_(
                Pelicula.resolucion == "4K",
                Pelicula.valoracion >= 7.0,
            )
        )
        .order_by(desc(Pelicula.valoracion))
        .limit(20)
    )
    result = await session.execute(query)
    en_4k = result.scalars().all()

    if en_4k:
        carruseles.append(CarruselCategoria(
            titulo="Obras maestras en 4K",
            slug="4k",
            items=[_pelicula_a_resumen(p) for p in en_4k],
        ))

    # ─── Carrusel 3: Mejor valoradas ────────────────────
    query = (
        select(Pelicula)
        .where(Pelicula.valoracion >= 7.5)
        .order_by(desc(Pelicula.valoracion))
        .limit(20)
    )
    result = await session.execute(query)
    top_rated = result.scalars().all()

    if top_rated:
        carruseles.append(CarruselCategoria(
            titulo="Mejor valoradas",
            slug="top-rated",
            items=[_pelicula_a_resumen(p) for p in top_rated],
        ))

    # ─── Carrusel 4: Series ─────────────────────────────
    query = select(Serie).order_by(desc(Serie.valoracion)).limit(20)
    result = await session.execute(query)
    todas_series = result.scalars().all()

    if todas_series:
        carruseles.append(CarruselCategoria(
            titulo="Series",
            slug="series",
            items=[_serie_a_resumen(s) for s in todas_series],
        ))

    # ─── Carruseles por género ──────────────────────────
    # Obtener todos los géneros que tienen películas
    result = await session.execute(
        select(Genero).order_by(Genero.nombre)
    )
    generos = result.scalars().all()

    for genero in generos:
        # Películas de este género
        query = (
            select(Pelicula)
            .join(PeliculaGenero, PeliculaGenero.pelicula_id == Pelicula.id)
            .where(PeliculaGenero.genero_id == genero.id)
            .order_by(desc(Pelicula.valoracion))
            .limit(20)
        )
        result = await session.execute(query)
        pelis_genero = result.scalars().all()

        # Series de este género
        query = (
            select(Serie)
            .join(SerieGenero, SerieGenero.serie_id == Serie.id)
            .where(SerieGenero.genero_id == genero.id)
            .order_by(desc(Serie.valoracion))
            .limit(10)
        )
        result = await session.execute(query)
        series_genero = result.scalars().all()

        items = [_pelicula_a_resumen(p) for p in pelis_genero]
        items += [_serie_a_resumen(s) for s in series_genero]

        if len(items) >= 3:  # Solo crear carrusel si hay al menos 3 items
            carruseles.append(CarruselCategoria(
                titulo=genero.nombre,
                slug=genero.nombre.lower().replace(" ", "-").replace("ó", "o").replace("í", "i").replace("é", "e").replace("á", "a").replace("ú", "u"),
                items=items[:20],
            ))

    return carruseles


# ═══════════════════════════════════════════════════════════
# 3. GET /search — Búsqueda y filtros avanzados
# ═══════════════════════════════════════════════════════════

@router.get("/search", response_model=dict)
async def buscar_media(
    q: Optional[str] = Query(None, description="Texto de búsqueda (título, actor)"),
    genero: Optional[str] = Query(None, description="Nombre del género"),
    anio_desde: Optional[int] = Query(None, description="Año mínimo"),
    anio_hasta: Optional[int] = Query(None, description="Año máximo"),
    resolucion: Optional[str] = Query(None, description="Calidad: 4K, 1080p, 720p"),
    tipo: Optional[str] = Query(None, description="Filtrar por tipo: pelicula, serie"),
    orden: str = Query("valoracion", description="Ordenar por: valoracion, anio, titulo, recientes"),
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(24, ge=1, le=100),
    session: AsyncSession = Depends(obtener_sesion),
):
    """
    Búsqueda y filtrado avanzado de películas y series.
    Combina búsqueda por texto con filtros por género, año, calidad y tipo.
    """
    resultados: List[MediaResumen] = []

    # ─── Buscar películas ───────────────────────────────
    if tipo is None or tipo == "pelicula":
        query = select(Pelicula)
        filtros = []

        # Búsqueda por texto (título o actor)
        if q:
            texto = f"%{q}%"
            # Buscar en título
            filtro_titulo = or_(
                Pelicula.titulo.ilike(texto),
                Pelicula.titulo_original.ilike(texto),
            )
            # Buscar en actores
            subquery_actor = (
                select(PeliculaActor.pelicula_id)
                .join(Actor, Actor.id == PeliculaActor.actor_id)
                .where(Actor.nombre.ilike(texto))
            )
            filtros.append(or_(filtro_titulo, Pelicula.id.in_(subquery_actor)))

        # Filtro por género
        if genero:
            subquery_genero = (
                select(PeliculaGenero.pelicula_id)
                .join(Genero, Genero.id == PeliculaGenero.genero_id)
                .where(Genero.nombre.ilike(f"%{genero}%"))
            )
            filtros.append(Pelicula.id.in_(subquery_genero))

        # Filtro por año
        if anio_desde:
            filtros.append(Pelicula.anio >= anio_desde)
        if anio_hasta:
            filtros.append(Pelicula.anio <= anio_hasta)

        # Filtro por resolución
        if resolucion:
            filtros.append(Pelicula.resolucion == resolucion)

        if filtros:
            query = query.where(and_(*filtros))

        # Ordenamiento
        if orden == "valoracion":
            query = query.order_by(desc(Pelicula.valoracion))
        elif orden == "anio":
            query = query.order_by(desc(Pelicula.anio))
        elif orden == "titulo":
            query = query.order_by(Pelicula.titulo)
        elif orden == "recientes":
            query = query.order_by(desc(Pelicula.fecha_escaneo))

        result = await session.execute(query)
        peliculas = result.scalars().all()
        resultados += [_pelicula_a_resumen(p) for p in peliculas]

    # ─── Buscar series ──────────────────────────────────
    if tipo is None or tipo == "serie":
        query = select(Serie)
        filtros = []

        if q:
            texto = f"%{q}%"
            filtro_titulo = or_(
                Serie.titulo.ilike(texto),
                Serie.titulo_original.ilike(texto),
            )
            subquery_actor = (
                select(SerieActor.serie_id)
                .join(Actor, Actor.id == SerieActor.actor_id)
                .where(Actor.nombre.ilike(texto))
            )
            filtros.append(or_(filtro_titulo, Serie.id.in_(subquery_actor)))

        if genero:
            subquery_genero = (
                select(SerieGenero.serie_id)
                .join(Genero, Genero.id == SerieGenero.genero_id)
                .where(Genero.nombre.ilike(f"%{genero}%"))
            )
            filtros.append(Serie.id.in_(subquery_genero))

        if anio_desde:
            filtros.append(Serie.anio_inicio >= anio_desde)
        if anio_hasta:
            filtros.append(Serie.anio_inicio <= anio_hasta)

        # Series no tienen resolución única, se omite ese filtro

        if filtros:
            query = query.where(and_(*filtros))

        if orden == "valoracion":
            query = query.order_by(desc(Serie.valoracion))
        elif orden == "anio":
            query = query.order_by(desc(Serie.anio_inicio))
        elif orden == "titulo":
            query = query.order_by(Serie.titulo)
        elif orden == "recientes":
            query = query.order_by(desc(Serie.fecha_escaneo))

        result = await session.execute(query)
        series = result.scalars().all()
        resultados += [_serie_a_resumen(s) for s in series]

    # ─── Ordenar combinados y paginar ───────────────────
    if orden == "valoracion":
        resultados.sort(key=lambda x: x.valoracion or 0, reverse=True)
    elif orden == "anio":
        resultados.sort(key=lambda x: x.anio or 0, reverse=True)
    elif orden == "titulo":
        resultados.sort(key=lambda x: x.titulo.lower())

    total = len(resultados)
    inicio = (pagina - 1) * por_pagina
    fin = inicio + por_pagina
    pagina_items = resultados[inicio:fin]

    return {
        "total": total,
        "pagina": pagina,
        "por_pagina": por_pagina,
        "total_paginas": (total + por_pagina - 1) // por_pagina,
        "resultados": pagina_items,
    }


# ═══════════════════════════════════════════════════════════
# 4. GET /{id} — Detalle completo
# ═══════════════════════════════════════════════════════════

@router.get("/{media_id}", response_model=MediaDetalle)
async def obtener_detalle(
    media_id: int,
    tipo: str = Query("pelicula", description="Tipo: pelicula o serie"),
    session: AsyncSession = Depends(obtener_sesion),
):
    """
    Devuelve todos los detalles de una película o serie específica,
    incluyendo info técnica, géneros, actores con personaje, y episodios (series).
    """
    if tipo == "pelicula":
        result = await session.execute(
            select(Pelicula).where(Pelicula.id == media_id)
        )
        p = result.scalar_one_or_none()
        if not p:
            raise HTTPException(status_code=404, detail="Película no encontrada")

        # Obtener actores con sus personajes
        actores_query = await session.execute(
            select(Actor, PeliculaActor.personaje)
            .join(PeliculaActor, PeliculaActor.actor_id == Actor.id)
            .where(PeliculaActor.pelicula_id == p.id)
        )
        actores = [
            {"id": a.id, "nombre": a.nombre, "foto_path": a.foto_path, "personaje": personaje}
            for a, personaje in actores_query.all()
        ]

        return MediaDetalle(
            id=p.id,
            tipo="pelicula",
            titulo=p.titulo,
            titulo_original=p.titulo_original,
            anio=p.anio,
            sinopsis=p.sinopsis,
            valoracion=p.valoracion,
            poster_path=p.poster_path,
            backdrop_path=p.backdrop_path,
            tmdb_id=p.tmdb_id,
            resolucion=p.resolucion,
            formato=p.formato,
            duracion_minutos=p.duracion_minutos,
            tamanio_gb=p.tamanio_gb,
            codec_video=p.codec_video,
            codec_audio=p.codec_audio,
            generos=[{"id": g.id, "nombre": g.nombre, "tmdb_id": g.tmdb_id} for g in p.generos],
            actores=actores,
            ruta_local=p.ruta_archivo,
        )

    elif tipo == "serie":
        result = await session.execute(
            select(Serie).where(Serie.id == media_id)
        )
        s = result.scalar_one_or_none()
        if not s:
            raise HTTPException(status_code=404, detail="Serie no encontrada")

        # Actores con personajes
        actores_query = await session.execute(
            select(Actor, SerieActor.personaje)
            .join(SerieActor, SerieActor.actor_id == Actor.id)
            .where(SerieActor.serie_id == s.id)
        )
        actores = [
            {"id": a.id, "nombre": a.nombre, "foto_path": a.foto_path, "personaje": personaje}
            for a, personaje in actores_query.all()
        ]

        # Episodios agrupados
        episodios = [
            {
                "id": ep.id,
                "temporada": ep.temporada,
                "numero": ep.numero,
                "titulo": ep.titulo,
                "resolucion": ep.resolucion,
                "duracion_minutos": ep.duracion_minutos,
                "formato": ep.formato,
            }
            for ep in sorted(s.episodios, key=lambda e: (e.temporada, e.numero))
        ]

        return MediaDetalle(
            id=s.id,
            tipo="serie",
            titulo=s.titulo,
            titulo_original=s.titulo_original,
            anio=s.anio_inicio,
            anio_fin=s.anio_fin,
            sinopsis=s.sinopsis,
            valoracion=s.valoracion,
            poster_path=s.poster_path,
            backdrop_path=s.backdrop_path,
            tmdb_id=s.tmdb_id,
            num_temporadas=s.num_temporadas,
            num_episodios=s.num_episodios,
            generos=[{"id": g.id, "nombre": g.nombre, "tmdb_id": g.tmdb_id} for g in s.generos],
            actores=actores,
            episodios=episodios,
            ruta_local=s.ruta_carpeta,
        )

    else:
        raise HTTPException(status_code=400, detail="Tipo debe ser 'pelicula' o 'serie'")


# ═══════════════════════════════════════════════════════════
# 5. GET /{id}/similar — Similares de TMDB con flag local
# ═══════════════════════════════════════════════════════════

@router.get("/{media_id}/similar", response_model=List[MediaSimilar])
async def obtener_similares(
    media_id: int,
    tipo: str = Query("pelicula", description="Tipo: pelicula o serie"),
    session: AsyncSession = Depends(obtener_sesion),
):
    """
    Consulta a TMDB por contenido similar y cruza con la base de datos
    local para indicar con un flag si ya lo tenemos descargado.
    """
    # Obtener el tmdb_id del contenido local
    if tipo == "pelicula":
        result = await session.execute(
            select(Pelicula).where(Pelicula.id == media_id)
        )
        item = result.scalar_one_or_none()
        if not item:
            raise HTTPException(status_code=404, detail="Película no encontrada")
        tmdb_id = item.tmdb_id
    elif tipo == "serie":
        result = await session.execute(
            select(Serie).where(Serie.id == media_id)
        )
        item = result.scalar_one_or_none()
        if not item:
            raise HTTPException(status_code=404, detail="Serie no encontrada")
        tmdb_id = item.tmdb_id
    else:
        raise HTTPException(status_code=400, detail="Tipo debe ser 'pelicula' o 'serie'")

    if not tmdb_id:
        return []  # No tiene TMDB asociado, no podemos buscar similares

    # Pedir recomendaciones a TMDB
    if tipo == "pelicula":
        similares_tmdb = await tmdb.obtener_recomendaciones_pelicula(tmdb_id)
    else:
        similares_tmdb = await tmdb.obtener_recomendaciones_serie(tmdb_id)

    # Obtener todos los tmdb_ids locales para cruzar
    result_pelis = await session.execute(
        select(Pelicula.tmdb_id, Pelicula.id).where(Pelicula.tmdb_id.isnot(None))
    )
    pelis_locales = {row[0]: row[1] for row in result_pelis.all()}

    result_series = await session.execute(
        select(Serie.tmdb_id, Serie.id).where(Serie.tmdb_id.isnot(None))
    )
    series_locales = {row[0]: row[1] for row in result_series.all()}

    # Construir respuesta con flag de disponibilidad local
    respuesta: List[MediaSimilar] = []
    for sim in similares_tmdb:
        sim_tmdb_id = sim.get("id")

        # Determinar si lo tenemos en local
        en_local = False
        local_id = None
        local_tipo = None

        if tipo == "pelicula" and sim_tmdb_id in pelis_locales:
            en_local = True
            local_id = pelis_locales[sim_tmdb_id]
            local_tipo = "pelicula"
        elif tipo == "serie" and sim_tmdb_id in series_locales:
            en_local = True
            local_id = series_locales[sim_tmdb_id]
            local_tipo = "serie"

        # Extraer año
        fecha = sim.get("release_date") or sim.get("first_air_date") or ""
        anio = int(fecha[:4]) if fecha and len(fecha) >= 4 else None

        respuesta.append(MediaSimilar(
            tmdb_id=sim_tmdb_id,
            titulo=sim.get("title") or sim.get("name", "Sin título"),
            titulo_original=sim.get("original_title") or sim.get("original_name"),
            anio=anio,
            poster_path=sim.get("poster_path"),
            valoracion=sim.get("vote_average"),
            sinopsis=sim.get("overview"),
            en_local=en_local,
            local_id=local_id,
            local_tipo=local_tipo,
        ))

    return respuesta
