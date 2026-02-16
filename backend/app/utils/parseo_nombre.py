"""
Utilidad para parsear y limpiar nombres de archivos/carpetas de video.
Extrae título, año, calidad y detecta si es serie.

Formatos soportados:
  - Prisioneros (2021) [BluRay 720p]
  - The.Matrix.1999.2160p.UHD.BluRay.x265.mkv
  - Breaking Bad S01E01 720p.mp4
  - Inception (2010) [1080p].mkv
  - El Padrino 1972 4K HDR.mkv
"""
import re
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class InfoParseada:
    """Resultado del parseo de un nombre de archivo/carpeta."""
    titulo: str = ""
    anio: Optional[int] = None
    resolucion: Optional[str] = None         # "4K", "1080p", "720p", "SD"
    calidad_origen: Optional[str] = None     # "BluRay", "WEB-DL", "HDRip", etc.
    es_serie: bool = False
    temporada: Optional[int] = None
    episodio: Optional[int] = None
    codec: Optional[str] = None              # "x265", "x264", "HEVC"
    hdr: bool = False
    nombre_original: str = ""


# Patrones para detectar series
PATRONES_SERIE = [
    re.compile(r'[Ss](\d{1,2})[Ee](\d{1,3})'),           # S01E01
    re.compile(r'(\d{1,2})x(\d{1,3})'),                    # 1x01
    re.compile(r'[Tt]emporada\s*(\d{1,2})'),               # Temporada 1
    re.compile(r'[Ss]eason\s*(\d{1,2})'),                   # Season 1
    re.compile(r'[Ss](\d{1,2})\s*-\s*[Ee](\d{1,3})'),     # S01 - E01
]

# Patrones de resolución
PATRONES_RESOLUCION = {
    '4K': re.compile(r'(?i)(2160p|4k|uhd)'),
    '1080p': re.compile(r'(?i)(1080p|fullhd|full\s*hd)'),
    '720p': re.compile(r'(?i)(720p|hd(?!r))'),
    '480p': re.compile(r'(?i)(480p|sd)'),
}

# Patrones de calidad/origen
PATRONES_CALIDAD = re.compile(
    r'(?i)(blu[\s\-]?ray|bdrip|brrip|web[\s\-]?dl|web[\s\-]?rip|webrip|'
    r'hdtv|hdrip|dvdrip|dvd|hdcam|cam|ts|screener|remux)'
)

# Patrones de codec
PATRONES_CODEC = re.compile(r'(?i)(x\.?265|h\.?265|hevc|x\.?264|h\.?264|av1|xvid|divx)')

# Patrón HDR
PATRON_HDR = re.compile(r'(?i)(hdr10\+?|hdr|dolby\s*vision|dv|hlg)')

# Patrón de año entre paréntesis o suelto
PATRON_ANIO_PARENTESIS = re.compile(r'\((\d{4})\)')
PATRON_ANIO_SUELTO = re.compile(r'(?<![0-9])(\d{4})(?![0-9p])')

# Basura común a eliminar del título
BASURA = re.compile(
    r'(?i)(\[.*?\]|\((?!\d{4}\))[^)]*\)|'
    r'blu[\s\-]?ray|bdrip|brrip|web[\s\-]?dl|webrip|hdtv|hdrip|dvdrip|'
    r'remux|x\.?265|x\.?264|h\.?265|h\.?264|hevc|av1|'
    r'2160p|1080p|720p|480p|4k|uhd|fullhd|'
    r'hdr10\+?|hdr|dolby\s*vision|dv|hlg|'
    r'aac|dts|atmos|ac3|flac|mp3|'
    r'multi|dual|spanish|english|castellano|latino|'
    r'proper|repack|extended|directors?\s*cut|'
    r'\b(mkv|mp4|avi)\b)'
)


def parsear_nombre(nombre: str) -> InfoParseada:
    """
    Parsea un nombre de archivo o carpeta y extrae la información relevante.

    Args:
        nombre: Nombre del archivo (con o sin extensión) o carpeta.

    Returns:
        InfoParseada con título, año, resolución, etc.
    """
    info = InfoParseada(nombre_original=nombre)

    # Quitar extensión si es un archivo
    extensiones_video = ('mkv', 'mp4', 'avi', 'mov', 'wmv', 'flv', 'm4v', 'ts')
    nombre_limpio = nombre
    if '.' in nombre and nombre.rsplit('.', 1)[-1].lower() in extensiones_video:
        nombre_limpio = os.path.splitext(nombre)[0]

    # Detectar si es serie
    for patron in PATRONES_SERIE:
        match = patron.search(nombre_limpio)
        if match:
            info.es_serie = True
            grupos = match.groups()
            if len(grupos) >= 1:
                info.temporada = int(grupos[0])
            if len(grupos) >= 2:
                info.episodio = int(grupos[1])
            break

    # Extraer año (preferir el que está entre paréntesis)
    match_anio = PATRON_ANIO_PARENTESIS.search(nombre_limpio)
    if match_anio:
        anio = int(match_anio.group(1))
        if 1900 <= anio <= 2030:
            info.anio = anio
    else:
        match_anio = PATRON_ANIO_SUELTO.search(nombre_limpio)
        if match_anio:
            anio = int(match_anio.group(1))
            if 1900 <= anio <= 2030:
                info.anio = anio

    # Extraer resolución
    for resolucion, patron in PATRONES_RESOLUCION.items():
        if patron.search(nombre_limpio):
            info.resolucion = resolucion
            break

    # Extraer calidad/origen
    match_calidad = PATRONES_CALIDAD.search(nombre_limpio)
    if match_calidad:
        info.calidad_origen = match_calidad.group(1).strip()

    # Extraer codec
    match_codec = PATRONES_CODEC.search(nombre_limpio)
    if match_codec:
        info.codec = match_codec.group(1).strip()

    # Detectar HDR
    if PATRON_HDR.search(nombre_limpio):
        info.hdr = True

    # Limpiar título: quitar año, tags entre corchetes, y basura
    titulo = nombre_limpio

    # Quitar año entre paréntesis
    titulo = PATRON_ANIO_PARENTESIS.sub('', titulo)

    # Si es serie, quitar el patrón SxxExx y todo lo que venga después
    if info.es_serie:
        for patron in PATRONES_SERIE:
            titulo = patron.split(titulo)[0]

    # Quitar toda la basura técnica
    titulo = BASURA.sub(' ', titulo)

    # Si hay un año suelto, cortar el título ahí
    if info.anio and not info.es_serie:
        match_pos = PATRON_ANIO_SUELTO.search(titulo)
        if match_pos:
            titulo = titulo[:match_pos.start()]

    # Limpiar: reemplazar puntos y guiones bajos por espacios
    titulo = titulo.replace('.', ' ').replace('_', ' ')

    # Quitar espacios múltiples y limpiar extremos
    titulo = re.sub(r'\s+', ' ', titulo).strip()
    titulo = titulo.strip('- ')

    info.titulo = titulo if titulo else nombre_limpio

    return info


def detectar_tipo_carpeta(ruta: str) -> str:
    """
    Intenta detectar si una carpeta contiene películas o series
    basándose en la estructura de subcarpetas y nombres.

    Returns:
        "peliculas", "series" o "mixto"
    """
    indicadores_serie = 0
    indicadores_pelicula = 0

    try:
        for entrada in os.scandir(ruta):
            if entrada.is_dir():
                nombre = entrada.name
                if re.search(r'(?i)(temporada|season|[Ss]\d{1,2})', nombre):
                    indicadores_serie += 1
                elif re.search(r'\(\d{4}\)', nombre):
                    indicadores_pelicula += 1
            elif entrada.is_file():
                nombre = entrada.name
                for patron in PATRONES_SERIE:
                    if patron.search(nombre):
                        indicadores_serie += 1
                        break
                else:
                    indicadores_pelicula += 1
    except PermissionError:
        pass

    if indicadores_serie > indicadores_pelicula:
        return "series"
    elif indicadores_pelicula > indicadores_serie:
        return "peliculas"
    return "mixto"
