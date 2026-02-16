# CineMax Local — Arquitectura del Proyecto

## Stack Tecnológico

### Backend
| Tecnología | Versión | Propósito |
|---|---|---|
| **Python** | 3.11+ | Lenguaje principal del servidor |
| **FastAPI** | 0.104+ | Framework API REST (async, rápido, autodocumentado) |
| **Uvicorn** | 0.24+ | Servidor ASGI para FastAPI |
| **SQLAlchemy** | 2.0+ | ORM para la base de datos |
| **SQLite** | 3 | Base de datos local (cero configuración) |
| **FFprobe** | (via ffmpeg) | Extracción de metadata técnica de archivos |
| **httpx** | 0.25+ | Cliente HTTP async para llamadas a TMDB |
| **Pydantic** | 2.0+ | Validación de datos y esquemas |

### Frontend
| Tecnología | Versión | Propósito |
|---|---|---|
| **React** | 18+ | Librería UI con componentes |
| **Vite** | 5+ | Bundler ultrarrápido (reemplaza CRA) |
| **Tailwind CSS** | 3.4+ | Utilidades CSS para diseño oscuro elegante |
| **React Router** | 6+ | Navegación SPA |
| **Axios** | 1.6+ | Cliente HTTP para comunicarse con el backend |
| **Swiper.js** | 11+ | Carruseles tipo Netflix (touch, responsive) |
| **Framer Motion** | 10+ | Animaciones fluidas |
| **React Query** | 5+ | Caché y gestión de estado del servidor |

### Herramientas
| Herramienta | Propósito |
|---|---|
| **FFmpeg/FFprobe** | Debe estar instalado en el sistema |
| **TMDB API v3** | Fuente de pósters, sinopsis, cast, etc. |

---

## Estructura de Carpetas

```
cinemax-local/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # Punto de entrada FastAPI
│   │   ├── config.py                # Variables de configuración
│   │   ├── database.py              # Conexión SQLite + SQLAlchemy
│   │   │
│   │   ├── models/                  # Modelos de base de datos
│   │   │   ├── __init__.py
│   │   │   ├── pelicula.py
│   │   │   ├── serie.py
│   │   │   ├── genero.py
│   │   │   └── actor.py
│   │   │
│   │   ├── schemas/                 # Esquemas Pydantic (request/response)
│   │   │   ├── __init__.py
│   │   │   ├── pelicula.py
│   │   │   ├── serie.py
│   │   │   └── comunes.py
│   │   │
│   │   ├── routers/                 # Endpoints agrupados
│   │   │   ├── __init__.py
│   │   │   ├── peliculas.py
│   │   │   ├── series.py
│   │   │   ├── escaneo.py           # Escanear carpetas del disco
│   │   │   ├── busqueda.py
│   │   │   └── configuracion.py
│   │   │
│   │   ├── services/                # Lógica de negocio
│   │   │   ├── __init__.py
│   │   │   ├── escaner.py           # Escaneo de archivos en disco
│   │   │   ├── tmdb_client.py       # Integración con API de TMDB
│   │   │   ├── ffprobe_service.py   # Extracción de metadata técnica
│   │   │   └── matching.py          # Algoritmo para emparejar nombre→TMDB
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── parseo_nombre.py     # Limpiar nombres de archivo
│   │       └── constantes.py
│   │
│   ├── data/
│   │   └── cinemax.db              # Base de datos SQLite (se genera sola)
│   │
│   ├── cache/
│   │   └── imagenes/               # Caché local de pósters y backdrops
│   │
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── frontend/
│   ├── public/
│   │   └── favicon.svg
│   ├── src/
│   │   ├── main.jsx                # Punto de entrada React
│   │   ├── App.jsx                 # Componente raíz + Router
│   │   ├── index.css               # Tailwind imports + estilos globales
│   │   │
│   │   ├── components/             # Componentes reutilizables
│   │   │   ├── layout/
│   │   │   │   ├── Navbar.jsx
│   │   │   │   ├── Sidebar.jsx
│   │   │   │   └── Footer.jsx
│   │   │   ├── ui/
│   │   │   │   ├── HeroBanner.jsx       # Banner principal tipo Netflix
│   │   │   │   ├── CarruselFila.jsx     # Fila horizontal de contenido
│   │   │   │   ├── TarjetaPelicula.jsx  # Card individual
│   │   │   │   ├── FiltrosAvanzados.jsx
│   │   │   │   ├── BadgeCalidad.jsx     # Indicador 4K/1080p/720p
│   │   │   │   ├── BarraBusqueda.jsx
│   │   │   │   └── Loader.jsx
│   │   │   └── detalle/
│   │   │       ├── InfoPelicula.jsx     # Vista completa de detalles
│   │   │       ├── CastList.jsx
│   │   │       ├── Recomendaciones.jsx
│   │   │       └── InfoTecnica.jsx      # Resolución, formato, tamaño
│   │   │
│   │   ├── pages/                  # Vistas/Páginas
│   │   │   ├── Inicio.jsx          # Home con Hero + carruseles
│   │   │   ├── Peliculas.jsx       # Catálogo completo de películas
│   │   │   ├── Series.jsx          # Catálogo de series
│   │   │   ├── Detalle.jsx         # Página de detalles
│   │   │   ├── Busqueda.jsx        # Resultados de búsqueda
│   │   │   └── Configuracion.jsx   # Rutas de escaneo, ajustes
│   │   │
│   │   ├── hooks/                  # Custom hooks
│   │   │   ├── usePeliculas.js
│   │   │   ├── useBusqueda.js
│   │   │   └── useEscaneo.js
│   │   │
│   │   ├── services/               # Llamadas al backend
│   │   │   └── api.js
│   │   │
│   │   ├── context/                # Estado global (si se necesita)
│   │   │   └── AppContext.jsx
│   │   │
│   │   └── utils/
│   │       ├── constantes.js
│   │       └── formateadores.js
│   │
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── vite.config.js
│   ├── package.json
│   ├── .env.example
│   └── index.html
│
├── .gitignore
└── README.md
```

---

## Base de Datos — Esquema Conceptual

### Tabla: peliculas
- id, titulo, titulo_original, año, sinopsis
- tmdb_id, poster_path, backdrop_path
- ruta_archivo, formato, resolucion, duracion_minutos, tamaño_gb
- fecha_escaneo

### Tabla: series
- id, titulo, titulo_original, año_inicio, año_fin, sinopsis
- tmdb_id, poster_path, backdrop_path
- ruta_carpeta, num_temporadas, num_episodios
- fecha_escaneo

### Tabla: episodios
- id, serie_id, temporada, numero, titulo
- ruta_archivo, formato, resolucion, duracion_minutos

### Tabla: generos
- id, nombre, tmdb_id

### Tabla: pelicula_genero / serie_genero (muchos a muchos)

### Tabla: actores
- id, nombre, foto_path, tmdb_id

### Tabla: pelicula_actor / serie_actor (muchos a muchos)
- personaje (nombre del rol)

### Tabla: configuracion
- id, clave, valor (rutas de escaneo, API key, etc.)

---

## Cómo obtener tu API Key de TMDB (gratis)

1. Ve a https://www.themoviedb.org/signup y crea una cuenta gratuita
2. Inicia sesión y ve a: Perfil → Configuración → API
3. Solicita una API Key (elige "Developer" / uso personal)
4. Copia tu **API Key (v3 auth)** — la necesitarás en el archivo `.env`
