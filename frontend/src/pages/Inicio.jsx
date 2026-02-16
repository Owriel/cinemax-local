/**
 * Inicio — Página principal estilo Netflix.
 * Hero Banner con película destacada + filas de carruseles por categoría.
 * Usa React Query para gestionar las llamadas al backend.
 */
import { useQuery } from '@tanstack/react-query'
import HeroBanner from '../components/ui/HeroBanner'
import CarruselFila from '../components/ui/CarruselFila'
import Loader from '../components/ui/Loader'
import { obtenerHero, obtenerCarruseles } from '../services/api'

export default function Inicio() {
  // Película/serie destacada para el banner
  const {
    data: hero,
    isLoading: heroLoading,
    isError: heroError,
  } = useQuery({
    queryKey: ['hero'],
    queryFn: obtenerHero,
    refetchOnWindowFocus: false,
  })

  // Carruseles agrupados por categoría
  const {
    data: carruseles,
    isLoading: carruselesLoading,
    isError: carruselesError,
  } = useQuery({
    queryKey: ['carruseles'],
    queryFn: obtenerCarruseles,
    refetchOnWindowFocus: false,
  })

  // Estado de carga general
  if (heroLoading && carruselesLoading) {
    return <Loader texto="Cargando tu colección..." />
  }

  // Sin contenido: mostrar mensaje de bienvenida
  const sinContenido = heroError && carruselesError
  if (sinContenido) {
    return <PantallaVacia />
  }

  return (
    <div className="min-h-screen bg-fondo">
      {/* Hero Banner */}
      <HeroBanner media={hero} />

      {/* Carruseles de contenido */}
      <div className="-mt-16 relative z-10 pb-16">
        {carruselesLoading ? (
          <div className="py-12">
            <Loader texto="Cargando categorías..." />
          </div>
        ) : carruseles && carruseles.length > 0 ? (
          carruseles.map((carrusel) => (
            <CarruselFila
              key={carrusel.categoria}
              titulo={carrusel.titulo}
              items={carrusel.items}
            />
          ))
        ) : null}
      </div>
    </div>
  )
}


/** Pantalla cuando no hay contenido escaneado */
function PantallaVacia() {
  return (
    <div className="min-h-screen bg-fondo flex items-center justify-center">
      <div className="text-center max-w-md px-6">
        <div className="w-20 h-20 bg-fondo-card rounded-2xl flex items-center justify-center mx-auto mb-6">
          <span className="text-4xl">🎬</span>
        </div>
        <h2 className="text-white text-2xl font-semibold mb-3">
          Bienvenido a CineMax
        </h2>
        <p className="text-texto-secundario mb-6 leading-relaxed">
          Aún no hay contenido en tu biblioteca. Ve a{' '}
          <a href="/configuracion" className="text-acento hover:underline">
            Configuración
          </a>{' '}
          para añadir carpetas y escanear tu colección de películas y series.
        </p>
        <a
          href="/configuracion"
          className="inline-flex items-center gap-2 bg-acento text-white font-semibold px-6 py-3 rounded-lg hover:bg-red-700 transition-colors"
        >
          Configurar carpetas
        </a>
      </div>
    </div>
  )
}
