/**
 * Cliente API — Comunicación con el backend FastAPI.
 * Todos los endpoints de /api/media, /api/escaneo y /api/config.
 */
import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// Interceptor: extraer data automáticamente
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    console.error('Error API:', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

// ─── Media ───────────────────────────────────────────────

/** Película/serie destacada para el Hero Banner */
export const obtenerHero = () => api.get('/media/hero')

/** Carruseles agrupados por categoría */
export const obtenerCarruseles = () => api.get('/media/carousels')

/** Búsqueda y filtros avanzados */
export const buscarMedia = (params) => api.get('/media/search', { params })

/** Detalle completo de película o serie */
export const obtenerDetalle = (id, tipo = 'pelicula') =>
  api.get(`/media/${id}`, { params: { tipo } })

/** Contenido similar con flag de disponibilidad local */
export const obtenerSimilares = (id, tipo = 'pelicula') =>
  api.get(`/media/${id}/similar`, { params: { tipo } })

// ─── Escaneo ─────────────────────────────────────────────

/** Iniciar escaneo en background */
export const iniciarEscaneo = () => api.post('/escaneo/iniciar')

/** Estado del escaneo en curso */
export const obtenerEstadoEscaneo = () => api.get('/escaneo/estado')

// ─── Configuración ───────────────────────────────────────

/** Listar rutas de escaneo */
export const obtenerRutas = () => api.get('/config/rutas')

/** Añadir nueva ruta */
export const agregarRuta = (ruta, tipo = 'auto') =>
  api.post('/config/rutas', { ruta, tipo })

/** Eliminar ruta */
export const eliminarRuta = (id) => api.delete(`/config/rutas/${id}`)

/** Activar/desactivar ruta */
export const toggleRuta = (id) => api.patch(`/config/rutas/${id}/toggle`)

/** Estado del sistema */
export const obtenerEstadoSistema = () => api.get('/config/estado')

// ─── Utilidades de imágenes ──────────────────────────────

const TMDB_IMG = 'https://image.tmdb.org/t/p'

/** URL del póster (tamaño w500 por defecto) */
export const urlPoster = (path, tamanio = 'w500') =>
  path ? `${TMDB_IMG}/${tamanio}${path}` : null

/** URL del backdrop/fondo (tamaño w1280 por defecto) */
export const urlBackdrop = (path, tamanio = 'w1280') =>
  path ? `${TMDB_IMG}/${tamanio}${path}` : null

/** URL de foto de actor */
export const urlFotoActor = (path, tamanio = 'w185') =>
  path ? `${TMDB_IMG}/${tamanio}${path}` : null

export default api
