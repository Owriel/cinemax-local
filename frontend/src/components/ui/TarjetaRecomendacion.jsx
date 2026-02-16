/**
 * TarjetaRecomendacion — Póster de película similar con badge de disponibilidad.
 * Muestra "En tu biblioteca" (verde) si la tengo localmente,
 * o "No disponible localmente" (gris) si no.
 */
import { Link } from 'react-router-dom'
import { Star, CheckCircle, XCircle } from 'lucide-react'
import { urlPoster } from '../../services/api'
import { formatearValoracion } from '../../utils/formateadores'
import { POSTER_PLACEHOLDER } from '../../utils/constantes'

export default function TarjetaRecomendacion({ similar }) {
  const poster = urlPoster(similar.poster_path)
  const tieneLocal = similar.en_local

  // Si está en local, linkeamos al detalle local; si no, solo mostramos info
  const contenido = (
    <div className="flex-shrink-0 w-[160px] sm:w-[180px] group/rec cursor-pointer">
      {/* Póster */}
      <div className="relative aspect-[2/3] rounded-lg overflow-hidden mb-2
                      ring-1 ring-white/10 group-hover/rec:ring-white/30 transition-all duration-300">
        <img
          src={poster || POSTER_PLACEHOLDER}
          alt={similar.titulo}
          className="w-full h-full object-cover group-hover/rec:scale-105 transition-transform duration-500"
          loading="lazy"
        />

        {/* Overlay en hover */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent
                        opacity-0 group-hover/rec:opacity-100 transition-opacity duration-300" />

        {/* Valoración en hover */}
        {similar.valoracion && (
          <div className="absolute bottom-2 left-2 flex items-center gap-1
                          opacity-0 group-hover/rec:opacity-100 transition-opacity duration-300">
            <Star size={13} fill="currentColor" className="text-amber-400" />
            <span className="text-white text-xs font-semibold">
              {formatearValoracion(similar.valoracion)}
            </span>
          </div>
        )}

        {/* Badge de disponibilidad — siempre visible */}
        <div className="absolute top-2 left-2 right-2">
          {tieneLocal ? (
            <span className="inline-flex items-center gap-1 bg-emerald-500/90 text-white
                             text-[10px] sm:text-xs font-semibold px-2 py-1 rounded-full
                             shadow-lg shadow-emerald-500/30 backdrop-blur-sm">
              <CheckCircle size={12} />
              En tu biblioteca
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 bg-gray-600/80 text-gray-300
                             text-[10px] sm:text-xs font-medium px-2 py-1 rounded-full
                             backdrop-blur-sm">
              <XCircle size={12} />
              No disponible
            </span>
          )}
        </div>
      </div>

      {/* Título y año */}
      <p className="text-texto text-sm font-medium leading-tight truncate
                    group-hover/rec:text-white transition-colors">
        {similar.titulo}
      </p>
      {similar.anio && (
        <p className="text-texto-apagado text-xs mt-0.5">{similar.anio}</p>
      )}
    </div>
  )

  // Envolver en Link solo si está en la biblioteca local
  if (tieneLocal && similar.local_id && similar.local_tipo) {
    return (
      <Link to={`/detalle/${similar.local_tipo}/${similar.local_id}`}>
        {contenido}
      </Link>
    )
  }

  return contenido
}
