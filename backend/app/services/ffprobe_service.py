"""
Servicio de FFprobe.
Extrae información técnica de los archivos de video:
resolución, duración, codecs, tamaño, etc.
"""
import asyncio
import json
import os
import logging
from dataclasses import dataclass
from typing import Optional

from app.config import config

logger = logging.getLogger(__name__)


@dataclass
class InfoTecnica:
    """Metadata técnica extraída de un archivo de video."""
    resolucion: Optional[str] = None         # "4K", "1080p", "720p", "SD"
    ancho: Optional[int] = None
    alto: Optional[int] = None
    duracion_minutos: Optional[int] = None
    duracion_segundos: Optional[float] = None
    codec_video: Optional[str] = None        # "H.265", "H.264", "AV1"
    codec_audio: Optional[str] = None        # "AAC", "DTS", "AC3", "TrueHD"
    formato: Optional[str] = None            # "mkv", "mp4"
    tamanio_gb: Optional[float] = None
    bitrate_kbps: Optional[int] = None
    fps: Optional[float] = None
    canales_audio: Optional[int] = None
    idioma_audio: Optional[str] = None


def _clasificar_resolucion(ancho: int, alto: int) -> str:
    """Clasifica la resolución basándose en el ancho del video."""
    if ancho >= 3840 or alto >= 2160:
        return "4K"
    elif ancho >= 1920 or alto >= 1080:
        return "1080p"
    elif ancho >= 1280 or alto >= 720:
        return "720p"
    elif ancho >= 720 or alto >= 480:
        return "480p"
    return "SD"


def _normalizar_codec_video(codec: str) -> str:
    """Normaliza el nombre del codec de video a un formato legible."""
    codec = codec.lower()
    mapeo = {
        'h264': 'H.264', 'avc': 'H.264', 'avc1': 'H.264',
        'h265': 'H.265', 'hevc': 'H.265',
        'av1': 'AV1',
        'vp9': 'VP9', 'vp8': 'VP8',
        'mpeg4': 'MPEG-4', 'mpeg2video': 'MPEG-2',
        'xvid': 'XviD', 'divx': 'DivX',
    }
    for clave, valor in mapeo.items():
        if clave in codec:
            return valor
    return codec.upper()


def _normalizar_codec_audio(codec: str) -> str:
    """Normaliza el nombre del codec de audio."""
    codec = codec.lower()
    mapeo = {
        'aac': 'AAC', 'mp3': 'MP3', 'ac3': 'AC3',
        'eac3': 'E-AC3', 'dts': 'DTS',
        'truehd': 'TrueHD', 'mlp': 'TrueHD',
        'flac': 'FLAC', 'opus': 'Opus',
        'vorbis': 'Vorbis', 'pcm': 'PCM',
    }
    for clave, valor in mapeo.items():
        if clave in codec:
            return valor
    return codec.upper()


async def obtener_info(ruta_archivo: str) -> Optional[InfoTecnica]:
    """
    Ejecuta FFprobe sobre un archivo y extrae toda la metadata técnica.

    Args:
        ruta_archivo: Ruta completa al archivo de video.

    Returns:
        InfoTecnica con todos los datos, o None si falla.
    """
    if not os.path.isfile(ruta_archivo):
        logger.warning(f"Archivo no encontrado: {ruta_archivo}")
        return None

    ffprobe = config.ffprobe_path or "ffprobe"

    cmd = [
        ffprobe,
        '-v', 'quiet',
        '-print_format', 'json',
        '-show_format',
        '-show_streams',
        ruta_archivo
    ]

    try:
        proceso = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proceso.communicate(), timeout=30)

        if proceso.returncode != 0:
            logger.error(f"FFprobe falló para {ruta_archivo}: {stderr.decode()}")
            return None

        data = json.loads(stdout.decode())

    except asyncio.TimeoutError:
        logger.error(f"FFprobe timeout para: {ruta_archivo}")
        return None
    except FileNotFoundError:
        logger.error(
            "FFprobe no encontrado. Instálalo desde https://ffmpeg.org/download.html "
            "o configura FFPROBE_PATH en el archivo .env"
        )
        return None
    except json.JSONDecodeError:
        logger.error(f"FFprobe devolvió JSON inválido para: {ruta_archivo}")
        return None

    info = InfoTecnica()

    # Tamaño del archivo
    try:
        tamanio_bytes = os.path.getsize(ruta_archivo)
        info.tamanio_gb = round(tamanio_bytes / (1024 ** 3), 2)
    except OSError:
        pass

    # Formato contenedor
    formato_info = data.get('format', {})
    nombre_formato = formato_info.get('format_name', '')
    # Extraer extensión real del archivo
    info.formato = os.path.splitext(ruta_archivo)[1].lstrip('.').lower()

    # Duración
    duracion = formato_info.get('duration')
    if duracion:
        info.duracion_segundos = float(duracion)
        info.duracion_minutos = round(float(duracion) / 60)

    # Bitrate global
    bitrate = formato_info.get('bit_rate')
    if bitrate:
        info.bitrate_kbps = int(int(bitrate) / 1000)

    # Procesar streams
    streams = data.get('streams', [])

    for stream in streams:
        tipo = stream.get('codec_type', '')

        if tipo == 'video' and not info.codec_video:
            # Codec de video
            codec = stream.get('codec_name', '')
            info.codec_video = _normalizar_codec_video(codec)

            # Resolución
            ancho = stream.get('width', 0)
            alto = stream.get('height', 0)
            if ancho and alto:
                info.ancho = ancho
                info.alto = alto
                info.resolucion = _clasificar_resolucion(ancho, alto)

            # FPS
            r_frame_rate = stream.get('r_frame_rate', '')
            if '/' in r_frame_rate:
                num, den = r_frame_rate.split('/')
                if int(den) > 0:
                    info.fps = round(int(num) / int(den), 2)

        elif tipo == 'audio' and not info.codec_audio:
            # Codec de audio
            codec = stream.get('codec_name', '')
            info.codec_audio = _normalizar_codec_audio(codec)

            # Canales
            info.canales_audio = stream.get('channels')

            # Idioma
            tags = stream.get('tags', {})
            info.idioma_audio = tags.get('language', tags.get('LANGUAGE'))

    return info


async def verificar_ffprobe() -> bool:
    """Verifica si FFprobe está disponible en el sistema."""
    ffprobe = config.ffprobe_path or "ffprobe"
    try:
        proceso = await asyncio.create_subprocess_exec(
            ffprobe, '-version',
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        await proceso.communicate()
        return proceso.returncode == 0
    except FileNotFoundError:
        return False
