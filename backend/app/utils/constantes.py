"""Constantes del proyecto."""

# Clasificación de resolución
RESOLUCIONES = {
    "4K": {"min_ancho": 3840},
    "1080p": {"min_ancho": 1920},
    "720p": {"min_ancho": 1280},
    "SD": {"min_ancho": 0},
}

# Tamaños de imágenes TMDB
TMDB_POSTER_SIZES = ["w185", "w342", "w500", "w780", "original"]
TMDB_BACKDROP_SIZES = ["w780", "w1280", "original"]
TMDB_PROFILE_SIZES = ["w185", "h632", "original"]

# Patrones regex para detección de series
PATRONES_SERIE = [
    r"[Ss](\d{1,2})[Ee](\d{1,3})",      # S01E01
    r"(\d{1,2})x(\d{1,3})",               # 1x01
    r"[Tt]emporada\s*(\d{1,2})",           # Temporada 1
    r"[Ss]eason\s*(\d{1,2})",              # Season 1
]
