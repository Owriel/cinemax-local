"""
CineMax Local — Punto de entrada principal.
Servidor FastAPI para gestionar tu colección de películas y series.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import config
from app.database import crear_tablas
from app.routers import escaneo, configuracion, media
from app.services.tmdb_client import tmdb


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicialización y limpieza del servidor."""
    # Al arrancar: crear tablas si no existen
    await crear_tablas()
    print("✓ Base de datos inicializada")

    # Verificar conexión a TMDB
    tmdb_ok = await tmdb.verificar_conexion()
    print(f"{'✓' if tmdb_ok else '✗'} TMDB {'conectado' if tmdb_ok else 'NO conectado — revisa tu API key'}")

    print(f"✓ CineMax Local corriendo en http://localhost:{config.puerto}")
    print(f"  Docs interactivos: http://localhost:{config.puerto}/docs")
    yield
    # Al cerrar: limpiar cliente TMDB
    await tmdb.cerrar()
    print("CineMax Local detenido.")


app = FastAPI(
    title="CineMax Local",
    description="API para gestionar tu colección local de películas y series",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — permitir que el frontend React se conecte
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Puerto por defecto de Vite
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir imágenes cacheadas como archivos estáticos
app.mount("/cache", StaticFiles(directory="cache"), name="cache")

# Registrar routers activos
app.include_router(media.router, prefix="/api/media", tags=["Media"])
app.include_router(escaneo.router, prefix="/api/escaneo", tags=["Escaneo"])
app.include_router(configuracion.router, prefix="/api/config", tags=["Configuración"])


@app.get("/")
async def raiz():
    return {
        "app": "CineMax Local",
        "version": "1.0.0",
        "estado": "activo",
        "docs": "/docs",
    }


@app.get("/api/salud")
async def salud():
    """Endpoint de verificación de salud del servidor."""
    return {"estado": "ok"}
