"""
Router de escaneo.
Controla el proceso de escaneo de carpetas y descarga de metadata.
"""
import asyncio
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import obtener_sesion, async_session
from app.services.escaner import iniciar_escaneo_completo, estado_escaneo

router = APIRouter()


async def _tarea_escaneo():
    """Ejecuta el escaneo en background con su propia sesión de BD."""
    async with async_session() as session:
        await iniciar_escaneo_completo(session)


@router.post("/iniciar")
async def iniciar_escaneo(background_tasks: BackgroundTasks):
    """
    Lanza el escaneo de todas las rutas activas en background.
    No bloquea — consultar /estado para ver el progreso.
    """
    if estado_escaneo.en_curso:
        return {
            "mensaje": "Ya hay un escaneo en curso",
            "estado": estado_escaneo.to_dict(),
        }

    background_tasks.add_task(_tarea_escaneo)

    return {
        "mensaje": "Escaneo iniciado en background",
        "estado": estado_escaneo.to_dict(),
    }


@router.get("/estado")
async def obtener_estado_escaneo():
    """Devuelve el estado actual del escaneo (progreso, fase, errores)."""
    return estado_escaneo.to_dict()
