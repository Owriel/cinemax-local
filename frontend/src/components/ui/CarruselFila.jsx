/**
 * CarruselFila — Fila horizontal de contenido estilo Netflix.
 * Scroll horizontal con botones de navegación y título de categoría.
 * Usa scroll nativo CSS para rendimiento (sin dependencias pesadas).
 */
import { useRef, useState, useEffect } from 'react'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import TarjetaPelicula from './TarjetaPelicula'

export default function CarruselFila({ titulo, items = [] }) {
  const scrollRef = useRef(null)
  const [puedeIzq, setPuedeIzq] = useState(false)
  const [puedeDer, setPuedeDer] = useState(true)

  // Actualizar estado de botones al hacer scroll
  const actualizarBotones = () => {
    const el = scrollRef.current
    if (!el) return
    setPuedeIzq(el.scrollLeft > 10)
    setPuedeDer(el.scrollLeft < el.scrollWidth - el.clientWidth - 10)
  }

  useEffect(() => {
    actualizarBotones()
    const el = scrollRef.current
    if (el) {
      el.addEventListener('scroll', actualizarBotones, { passive: true })
      return () => el.removeEventListener('scroll', actualizarBotones)
    }
  }, [items])

  const scroll = (direccion) => {
    const el = scrollRef.current
    if (!el) return
    const cantidad = el.clientWidth * 0.75
    el.scrollBy({
      left: direccion === 'izq' ? -cantidad : cantidad,
      behavior: 'smooth',
    })
  }

  if (!items || items.length === 0) return null

  return (
    <section className="relative group/carrusel py-4">
      {/* Título del carrusel */}
      <h2 className="text-white text-lg sm:text-xl font-semibold mb-3 px-4 sm:px-6 lg:px-12">
        {titulo}
      </h2>

      {/* Contenedor del carrusel */}
      <div className="relative">

        {/* Botón izquierda */}
        {puedeIzq && (
          <button
            onClick={() => scroll('izq')}
            className="absolute left-0 top-0 bottom-8 z-10 w-12 flex items-center justify-center
                       bg-gradient-to-r from-fondo/90 to-transparent
                       opacity-0 group-hover/carrusel:opacity-100 transition-opacity duration-300"
            aria-label="Anterior"
          >
            <ChevronLeft size={28} className="text-white" />
          </button>
        )}

        {/* Botón derecha */}
        {puedeDer && (
          <button
            onClick={() => scroll('der')}
            className="absolute right-0 top-0 bottom-8 z-10 w-12 flex items-center justify-center
                       bg-gradient-to-l from-fondo/90 to-transparent
                       opacity-0 group-hover/carrusel:opacity-100 transition-opacity duration-300"
            aria-label="Siguiente"
          >
            <ChevronRight size={28} className="text-white" />
          </button>
        )}

        {/* Lista de tarjetas con scroll horizontal */}
        <div
          ref={scrollRef}
          className="flex gap-3 sm:gap-4 overflow-x-auto scrollbar-hide px-4 sm:px-6 lg:px-12 pb-2"
          style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}
        >
          {items.map((item) => (
            <TarjetaPelicula key={`${item.tipo}-${item.id}`} media={item} />
          ))}
        </div>

      </div>
    </section>
  )
}
