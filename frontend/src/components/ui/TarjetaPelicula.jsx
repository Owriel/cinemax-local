/**
 * TarjetaPelicula — Card individual de película/serie para carruseles y grids.
 * Muestra póster, título, año, valoración y badge de calidad.
 * Efecto hover: escala suave + overlay con info.
 */
import { Link } from 'react-router-dom'
import { Star } from 'lucide-react'
import BadgeCalidad from './BadgeCalidad'
import { urlPoster } from '../../services/api'
import { formatearValoracion } from '../../utils/formateadores'
import { POSTER_PLACEHOLDER } from '../../utils/constantes'

export default function TarjetaPelicula({ media }) {
  if (!media) return null

  const poster = urlPoster(media.poster_path)
  const tipo = media.tipo || 'pelicula'

  return (
    <Link
      to={`/detalle/${tipo}/${media.id}`}
      className="group relative flex-shrink-0 w-[150px] sm:w-[170px] lg:w-[190px] cursor-pointer"
    >
      {/* Contenedor del póster con efecto hover */}
      <div className="relative overflow-hidden rounded-lg shadow-lg shadow-black/30 tarjeta-hover">
        <img
          src={poster || POSTER_PLACEHOLDER}
          alt={media.titulo}
          loading="lazy"
          className="w-full aspect-[2/3] object-cover bg-fondo-card"
        />

        {/* Badge de calidad (esquina superior derecha) */}
        {media.resolucion && (
          <div className="absolute top-2 right-2">
            <BadgeCalidad calidad={media.resolucion} />
          </div>
        )}

        {/* Overlay hover con valoración */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300">
          <div className="absolute bottom-0 left-0 right-0 p-3">
            {media.valoracion && (
              <div className="flex items-center gap-1 text-amber-400 mb-1">
                <Star size={12} fill="currentColor" />
                <span className="text-xs font-semibold">{formatearValoracion(media.valoracion)}</span>
              </div>
            )}
            {media.generos && media.generos.length > 0 && (
              <p className="text-texto-apagado text-xs truncate">
                {media.generos.slice(0, 2).map(g => g.nombre).join(' · ')}
              </p>
            )}
          </div>
        </div>

        {/* Indicador de serie */}
        {tipo === 'serie' && (
          <div className="absolute top-2 left-2 bg-acento/90 text-white text-xs font-bold px-1.5 py-0.5 rounded">
            SERIE
          </div>
        )}
      </div>

      {/* Info debajo del póster */}
      <div className="mt-2 px-0.5">
        <h3 className="text-texto text-sm font-medium truncate group-hover:text-white transition-colors">
          {media.titulo}
        </h3>
        <p className="text-texto-apagado text-xs">
          {media.anio || ''}
        </p>
      </div>
    </Link>
  )
}
