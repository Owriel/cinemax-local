/**
 * HeroBanner — Banner principal estilo Netflix/Apple TV.
 * Muestra backdrop a pantalla completa, título grande, sinopsis, badges y botón.
 */
import { Link } from 'react-router-dom'
import { Play, Info, Star, Clock } from 'lucide-react'
import BadgeCalidad from './BadgeCalidad'
import { urlBackdrop } from '../../services/api'
import { formatearDuracion, formatearValoracion, formatearGeneros, truncar } from '../../utils/formateadores'

export default function HeroBanner({ media }) {
  if (!media) return <HeroBannerSkeleton />

  const backdrop = urlBackdrop(media.backdrop_path)
  const generos = formatearGeneros(media.generos)

  return (
    <section className="relative w-full h-[85vh] min-h-[500px] max-h-[900px] overflow-hidden">

      {/* Imagen de fondo */}
      {backdrop ? (
        <img
          src={backdrop}
          alt={media.titulo}
          className="absolute inset-0 w-full h-full object-cover object-top"
        />
      ) : (
        <div className="absolute inset-0 bg-gradient-to-br from-gray-900 to-black" />
      )}

      {/* Gradiente oscuro inferior (para que el texto sea legible) */}
      <div className="absolute inset-0 hero-gradient" />

      {/* Gradiente lateral izquierdo */}
      <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/30 to-transparent" />

      {/* Contenido */}
      <div className="absolute bottom-0 left-0 right-0 px-4 sm:px-6 lg:px-12 pb-16 sm:pb-24">
        <div className="max-w-[1800px] mx-auto">
          <div className="max-w-2xl animate-slide-up">

            {/* Tipo + Año */}
            <div className="flex items-center gap-3 mb-3">
              <span className="text-acento text-sm font-semibold uppercase tracking-wider">
                {media.tipo === 'serie' ? 'Serie' : 'Película'}
              </span>
              {media.anio && (
                <span className="text-texto-secundario text-sm">{media.anio}</span>
              )}
            </div>

            {/* Título */}
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold text-white leading-tight mb-4 drop-shadow-lg">
              {media.titulo}
            </h1>

            {/* Metadata: valoración, duración, calidad, géneros */}
            <div className="flex flex-wrap items-center gap-3 mb-4">
              {media.valoracion && (
                <div className="flex items-center gap-1 text-amber-400">
                  <Star size={16} fill="currentColor" />
                  <span className="text-sm font-semibold">{formatearValoracion(media.valoracion)}</span>
                </div>
              )}
              {media.duracion_minutos && (
                <div className="flex items-center gap-1 text-texto-secundario">
                  <Clock size={14} />
                  <span className="text-sm">{formatearDuracion(media.duracion_minutos)}</span>
                </div>
              )}
              {media.num_temporadas && (
                <span className="text-texto-secundario text-sm">
                  {media.num_temporadas} temporada{media.num_temporadas !== 1 ? 's' : ''}
                </span>
              )}
              <BadgeCalidad calidad={media.resolucion} />
              {media.codec_video && (
                <span className="text-xs text-texto-apagado border border-gray-700 px-2 py-0.5 rounded">
                  {media.codec_video}
                </span>
              )}
            </div>

            {/* Géneros */}
            {generos && (
              <p className="text-texto-secundario text-sm mb-4">{generos}</p>
            )}

            {/* Sinopsis */}
            {media.sinopsis && (
              <p className="text-texto text-sm sm:text-base leading-relaxed mb-6 max-w-xl">
                {truncar(media.sinopsis, 250)}
              </p>
            )}

            {/* Botones */}
            <div className="flex items-center gap-3">
              <Link
                to={`/detalle/${media.tipo}/${media.id}`}
                className="flex items-center gap-2 bg-white text-black font-semibold px-6 py-3 rounded-lg hover:bg-gray-200 transition-colors"
              >
                <Info size={18} />
                <span>Ver detalles</span>
              </Link>
              <Link
                to={`/detalle/${media.tipo}/${media.id}`}
                className="flex items-center gap-2 bg-white/20 text-white font-semibold px-6 py-3 rounded-lg hover:bg-white/30 transition-colors backdrop-blur-sm"
              >
                <Play size={18} />
                <span>Más info</span>
              </Link>
            </div>

          </div>
        </div>
      </div>
    </section>
  )
}


/** Skeleton loader mientras carga */
function HeroBannerSkeleton() {
  return (
    <section className="relative w-full h-[85vh] min-h-[500px] max-h-[900px] bg-fondo-card animate-pulse">
      <div className="absolute bottom-0 left-0 px-4 sm:px-6 lg:px-12 pb-24">
        <div className="max-w-2xl space-y-4">
          <div className="h-4 bg-gray-800 rounded w-24" />
          <div className="h-14 bg-gray-800 rounded w-96" />
          <div className="h-4 bg-gray-800 rounded w-64" />
          <div className="h-20 bg-gray-800 rounded w-full" />
          <div className="flex gap-3">
            <div className="h-12 bg-gray-800 rounded w-40" />
            <div className="h-12 bg-gray-800 rounded w-32" />
          </div>
        </div>
      </div>
    </section>
  )
}
