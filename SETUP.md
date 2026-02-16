# CineMax Local — Guía de Instalación

## Prerrequisitos

Antes de empezar, necesitas tener instalado:

- **Python 3.11+** → https://www.python.org/downloads/
- **Node.js 18+** → https://nodejs.org/
- **FFmpeg** (incluye FFprobe) → https://ffmpeg.org/download.html
- **Git** (opcional) → https://git-scm.com/

### Verificar que todo está instalado:
```bash
python --version       # Python 3.11+
node --version         # v18+
npm --version          # 9+
ffprobe -version       # ffprobe version N.N
```

---

## Paso 1: Clonar o copiar el proyecto

```bash
# Si usas git:
git init cinemax-local
cd cinemax-local

# O simplemente entra a la carpeta del proyecto:
cd cinemax-local
```

---

## Paso 2: Configurar el Backend (Python + FastAPI)

```bash
# 1. Entrar a la carpeta backend
cd backend

# 2. Crear entorno virtual de Python
python -m venv .venv

# 3. Activar el entorno virtual
# En Windows (PowerShell):
.venv\Scripts\Activate.ps1
# En Windows (CMD):
.venv\Scripts\activate.bat
# En Mac/Linux:
source .venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Copiar y configurar variables de entorno
cp .env.example .env
# Edita .env con tu editor favorito y rellena:
#   - TMDB_API_KEY (tu clave de TMDB)
#   - RUTA_PELICULAS (ej: D:/Peliculas)
#   - RUTA_SERIES (ej: D:/Series)

# 6. Probar que arranca
uvicorn app.main:app --reload --port 8000

# Deberías ver:
#   ✓ Base de datos inicializada
#   ✓ CineMax Local corriendo en http://localhost:8000
# Visita http://localhost:8000/docs para ver la documentación interactiva
```

---

## Paso 3: Configurar el Frontend (React + Vite + Tailwind)

```bash
# 1. Abrir OTRA terminal (dejar el backend corriendo)
# 2. Entrar a la carpeta frontend
cd frontend

# 3. Instalar dependencias de Node.js
npm install

# 4. Arrancar el servidor de desarrollo
npm run dev

# Abrirá en http://localhost:5173
# El proxy de Vite redirige /api → http://localhost:8000
```

---

## Paso 4: Verificar que todo funciona

1. Backend corriendo en → http://localhost:8000
2. Docs interactivos en → http://localhost:8000/docs
3. Frontend corriendo en → http://localhost:5173
4. Salud del API → http://localhost:8000/api/salud

---

## Comandos útiles

```bash
# Backend (desde /backend, con entorno virtual activo):
uvicorn app.main:app --reload --port 8000    # Desarrollo con auto-reload

# Frontend (desde /frontend):
npm run dev       # Desarrollo
npm run build     # Compilar para producción
npm run preview   # Previsualizar build
```

---

## Estructura de desarrollo

Los próximos pasos para implementar la lógica son:
1. **Prompt 2**: Escaneo de archivos + FFprobe + parseo de nombres
2. **Prompt 3**: Integración con TMDB (búsqueda, descarga de metadata e imágenes)
3. **Prompt 4**: Endpoints de la API (listado, filtros, búsqueda, detalle)
4. **Prompt 5**: Frontend — Hero Banner, carruseles, tarjetas
5. **Prompt 6**: Frontend — Vista de detalle, filtros avanzados, búsqueda
6. **Prompt 7**: Pulido final, animaciones, rendimiento
