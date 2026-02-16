/** Constantes de la aplicación */

export const CALIDADES = ['4K', '1080p', '720p', '480p']

export const ORDENES = [
  { valor: 'valoracion', etiqueta: 'Mejor valoradas' },
  { valor: 'recientes', etiqueta: 'Recién añadidas' },
  { valor: 'anio', etiqueta: 'Año' },
  { valor: 'titulo', etiqueta: 'Título A-Z' },
]

export const TIPOS_CONTENIDO = [
  { valor: '', etiqueta: 'Todo' },
  { valor: 'pelicula', etiqueta: 'Películas' },
  { valor: 'serie', etiqueta: 'Series' },
]

// Colores para badges de calidad
export const COLORES_CALIDAD = {
  '4K': 'bg-amber-500 text-black',
  '1080p': 'bg-blue-500 text-white',
  '720p': 'bg-emerald-600 text-white',
  '480p': 'bg-gray-500 text-white',
  'SD': 'bg-gray-600 text-white',
}

// Placeholder para imágenes sin póster
export const POSTER_PLACEHOLDER = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="300" height="450" fill="%23222"%3E%3Crect width="300" height="450"/%3E%3Ctext x="150" y="225" fill="%23555" font-size="18" text-anchor="middle" dominant-baseline="middle" font-family="sans-serif"%3ESin póster%3C/text%3E%3C/svg%3E'
