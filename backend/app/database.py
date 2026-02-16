"""
Configuración de la base de datos SQLite con SQLAlchemy async.
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import config

# Motor async de SQLAlchemy
engine = create_async_engine(
    config.database_url,
    echo=False,  # Cambiar a True para debug SQL
)

# Fábrica de sesiones
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Clase base para todos los modelos."""
    pass


async def crear_tablas():
    """Crea todas las tablas en la base de datos."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def obtener_sesion():
    """Generador de sesiones para inyección de dependencias en FastAPI."""
    async with async_session() as session:
        yield session
