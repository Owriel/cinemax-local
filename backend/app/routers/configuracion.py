"""
Router de configuración.
Gestiona rutas de escaneo desde la interfaz web.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from app.database import obtener_sesion
from app.models.ruta_escaneo import RutaEscaneo
from app.services.tmdb_client import tmdb
from app.services.ffprobe_service import verificar_ffprobe

router = APIRouter()


# ─── Schemas ──────────────────────────────────────────────

class RutaCrear(BaseModel):
    ruta: str
    tipo: str = "auto"  # "peliculas", "series", "auto"


class RutaRespuesta(BaseModel):
    id: int
    ruta: str
    tipo: str
    activa: bool
    archivos_encontrados: int
    ultimo_escaneo: Optional[str] = None

    class Config:
        from_attributes = True


class EstadoSistema(BaseModel):
    tmdb_conectado: bool
    ffprobe_disponible: bool
    rutas_configuradas: int
    total_peliculas: int
    total_series: int


# ─── Endpoints de Rutas ──────────────────────────────────

@router.get("/rutas", response_model=List[RutaRespuesta])
async def listar_rutas(session: AsyncSession = Depends(obtener_sesion)):
    """Lista todas las rutas de escaneo configuradas."""
    result = await session.execute(
        select(RutaEscaneo).order_by(RutaEscaneo.fecha_creacion.desc())
    )
    rutas = result.scalars().all()

    return [
        RutaRespuesta(
            id=r.id,
            ruta=r.ruta,
            tipo=r.tipo,
            activa=r.activa,
            archivos_encontrados=r.archivos_encontrados or 0,
            ultimo_escaneo=r.ultimo_escaneo.isoformat() if r.ultimo_escaneo else None,
        )
        for r in rutas
    ]


@router.post("/rutas", response_model=RutaRespuesta)
async def agregar_ruta(datos: RutaCrear, session: AsyncSession = Depends(obtener_sesion)):
    """Añade una nueva ruta de escaneo."""
    # Verificar que no exista ya
    result = await session.execute(
        select(RutaEscaneo).where(RutaEscaneo.ruta == datos.ruta)
    )
    existente = result.scalar_one_or_none()
    if existente:
        raise HTTPException(status_code=400, detail="Esta ruta ya está configurada")

    # Validar tipo
    if datos.tipo not in ("peliculas", "series", "auto"):
        raise HTTPException(status_code=400, detail="Tipo debe ser: peliculas, series o auto")

    nueva_ruta = RutaEscaneo(
        ruta=datos.ruta,
        tipo=datos.tipo,
        activa=True,
    )
    session.add(nueva_ruta)
    await session.commit()
    await session.refresh(nueva_ruta)

    return RutaRespuesta(
        id=nueva_ruta.id,
        ruta=nueva_ruta.ruta,
        tipo=nueva_ruta.tipo,
        activa=nueva_ruta.activa,
        archivos_encontrados=0,
        ultimo_escaneo=None,
    )


@router.delete("/rutas/{ruta_id}")
async def eliminar_ruta(ruta_id: int, session: AsyncSession = Depends(obtener_sesion)):
    """Elimina una ruta de escaneo."""
    result = await session.execute(
        select(RutaEscaneo).where(RutaEscaneo.id == ruta_id)
    )
    ruta = result.scalar_one_or_none()
    if not ruta:
        raise HTTPException(status_code=404, detail="Ruta no encontrada")

    await session.delete(ruta)
    await session.commit()
    return {"mensaje": "Ruta eliminada correctamente"}


@router.patch("/rutas/{ruta_id}/toggle")
async def toggle_ruta(ruta_id: int, session: AsyncSession = Depends(obtener_sesion)):
    """Activa o desactiva una ruta de escaneo."""
    result = await session.execute(
        select(RutaEscaneo).where(RutaEscaneo.id == ruta_id)
    )
    ruta = result.scalar_one_or_none()
    if not ruta:
        raise HTTPException(status_code=404, detail="Ruta no encontrada")

    ruta.activa = not ruta.activa
    await session.commit()
    return {"mensaje": f"Ruta {'activada' if ruta.activa else 'desactivada'}", "activa": ruta.activa}


# ─── Estado del Sistema ───────────────────────────────────

@router.get("/estado")
async def estado_sistema(session: AsyncSession = Depends(obtener_sesion)):
    """Verifica el estado del sistema: TMDB, FFprobe, rutas, conteos."""
    from app.models.pelicula import Pelicula
    from app.models.serie import Serie
    from sqlalchemy import func

    tmdb_ok = await tmdb.verificar_conexion()
    ffprobe_ok = await verificar_ffprobe()

    rutas_count = await session.execute(select(func.count(RutaEscaneo.id)))
    peliculas_count = await session.execute(select(func.count(Pelicula.id)))
    series_count = await session.execute(select(func.count(Serie.id)))

    return {
        "tmdb_conectado": tmdb_ok,
        "ffprobe_disponible": ffprobe_ok,
        "rutas_configuradas": rutas_count.scalar() or 0,
        "total_peliculas": peliculas_count.scalar() or 0,
        "total_series": series_count.scalar() or 0,
    }
