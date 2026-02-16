/**
 * Detalle — Vista completa de película o serie.
 *
 * Layout Premium:
 * ┌─────────────────────────────────────────────────────────┐
 * │  BACKDROP DIFUMINADO (full-width)                       │
 * │  ┌──────────┐  Título grande                            │
 * │  │  PÓSTER   │  Año · Duración · Calidad · Codec        │
 * │  │           │  ★ 8.5 · Géneros                         │
 * │  │           │  Sinopsis completa...                     │
 * │  └──────────┘  Info técnica del archivo                  │
 * ├─────────────────────────────────────────────────────────┤
 * │  REPARTO PRINCIPAL (scroll horizontal)                  │
 * ├─────────────────────────────────────────────────────────┤
 * │  RECOMENDACIONES  (con badges "En tu biblioteca")       │
 * └─────────────────────────────────────────────────────────┘
 */
import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import {
  Star, Clock, HardDrive, Film, Tv, Calendar, FileVideo, Volume2, Layers,
} from 'lucide-react'
import { obtenerDetalle, obtenerSimilares, urlBackdrop, urlPoster } from '../services/api'
import {
  formatearDuracion, formatearTamanio, formatearValoracion, formatearGeneros,
} from '../utils/formateadores'
import { POSTER_PLACEHOLDER } from '../utils/constantes'
import BadgeCalidad from '../components/ui/BadgeCalidad'
import TarjetaActor from '../components/ui/TarjetaActor'
import TarjetaRecomendacion from '../components/ui/TarjetaRecomendacion'
import Loader from '../components/ui/Loader'


export default function Detalle() {
  const { tipo, id } = useParams()

  // ─── Datos principales ──────────────────────────────────
  const {
    data: media,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ['detalle', tipo, id],
    queryFn: () => obtenerDetalle(id, tipo),
    enabled: !!id,
  })

  // ─── Recomendaciones ────────────────────────────────────
  const {
    data: similares,
    isLoading: similaresLoading,
  } = useQuery({
    queryKey: ['similares', tipo, id],
    queryFn: () => obtenerSimilares(id, tipo),
    enabled: !!id && !!media,
  })

  // Estados de carga y error
  if (isLoading) return <Loader texto="Cargando detalles..." />
  if (isError || !media) return <PantallaError />

  const backdrop = urlBackdrop(media.backdrop_path)
  const poster = urlPoster(media.poster_path)
  const generos = formatearGeneros(media.generos)
  const esSerie = media.tipo === 'serie'

  return (
    <div className="min-h-screen bg-fondo">

      {/* ═══ BACKDROP DIFUMINADO ═══ */}
      <div className="relative w-full h-[70vh] min-h-[450px] max-h-[750px] overflow-hidden">
        {backdrop ? (
          <img
            src={backdrop}
            alt=""
            className="absolute inset-0 w-full h-full object-cover object-top blur-sm scale-105"
          />
        ) : (
          <div className="absolute inset-0 bg-gradient-to-br from-gray-900 to-black" />
        )}

        {/* Gradientes para fusionar con el fondo */}
        <div className="absolute inset-0 bg-gradient-to-t from-fondo via-fondo/70 to-fondo/30" />
        <div className="absolute inset-0 bg-gradient-to-r from-fondo/80 via-transparent to-fondo/40" />
      </div>

      {/* ═══ CONTENIDO PRINCIPAL ═══ */}
      <div className="relative z-10 max-w-[1400px] mx-auto px-4 sm:px-6 lg:px-12 -mt-[45vh]">
        <div className="flex flex-col lg:flex-row gap-8 lg:gap-12 animate-fade-in">

          {/* ── PÓSTER ── */}
          <div className="flex-shrink-0 mx-auto lg:mx-0">
            <div className="w-[240px] sm:w-[280px] lg:w-[300px] aspect-[2/3] rounded-xl overflow-hidden
                            shadow-2xl shadow-black/60 ring-1 ring-white/10">
              <img
                src={poster || POSTER_PLACEHOLDER}
                alt={media.titulo}
                className="w-full h-full object-cover"
              />
            </div>
          </div>

          {/* ── INFO ── */}
          <div className="flex-1 min-w-0">

            {/* Tipo badge */}
            <div className="flex items-center gap-3 mb-3">
              {esSerie ? (
                <span className="inline-flex items-center gap-1.5 text-purple-400 text-sm font-semibold uppercase tracking-wider">
                  <Tv size={15} /> Serie
                </span>
              ) : (
                <span className="inline-flex items-center gap-1.5 text-acento text-sm font-semibold uppercase tracking-wider">
                  <Film size={15} /> Película
                </span>
              )}
              {media.anio && (
                <span className="text-texto-secundario text-sm flex items-center gap-1">
                  <Calendar size={13} /> {media.anio}{media.anio_fin ? ` – ${media.anio_fin}` : ''}
                </span>
              )}
            </div>

            {/* Título */}
            <h1 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white leading-tight mb-2">
              {media.titulo}
            </h1>

            {/* Título original */}
            {media.titulo_original && media.titulo_original !== media.titulo && (
              <p className="text-texto-apagado text-sm italic mb-4">
                {media.titulo_original}
              </p>
            )}

            {/* Metadata primera línea: valoración, duración/temporadas, calidad */}
            <div className="flex flex-wrap items-center gap-3 mb-4">
              {media.valoracion && (
                <div className="flex items-center gap-1.5 bg-amber-500/15 text-amber-400 px-3 py-1 rounded-full">
                  <Star size={15} fill="currentColor" />
                  <span className="text-sm font-bold">{formatearValoracion(media.valoracion)}</span>
                  <span className="text-amber-400/60 text-xs">/ 10</span>
                </div>
              )}
              {media.duracion_minutos && !esSerie && (
                <div className="flex items-center gap-1.5 text-texto-secundario">
                  <Clock size={14} />
                  <span className="text-sm">{formatearDuracion(media.duracion_minutos)}</span>
                </div>
              )}
              {esSerie && media.num_temporadas && (
                <div className="flex items-center gap-1.5 text-texto-secundario">
                  <Layers size={14} />
                  <span className="text-sm">
                    {media.num_temporadas} temporada{media.num_temporadas !== 1 ? 's' : ''}
                    {media.num_episodios ? ` · ${media.num_episodios} episodios` : ''}
                  </span>
                </div>
              )}
              <BadgeCalidad calidad={media.resolucion} />
            </div>

            {/* Géneros como pills */}
            {generos && (
              <div className="flex flex-wrap gap-2 mb-5">
                {media.generos.map((g) => (
                  <span
                    key={g.id}
                    className="text-xs text-texto-secundario border border-gray-700 px-3 py-1 rounded-full
                               hover:border-gray-500 hover:text-texto transition-colors"
                  >
                    {g.nombre}
                  </span>
                ))}
              </div>
            )}

            {/* Sinopsis completa */}
            {media.sinopsis && (
              <div className="mb-6">
                <h3 className="text-white text-sm font-semibold uppercase tracking-wider mb-2">
                  Sinopsis
                </h3>
                <p className="text-texto text-sm sm:text-base leading-relaxed max-w-2xl">
                  {media.sinopsis}
                </p>
              </div>
            )}

            {/* Info técnica del archivo local */}
            <InfoTecnica media={media} esSerie={esSerie} />

          </div>
        </div>
      </div>

      {/* ═══ REPARTO PRINCIPAL ═══ */}
      {media.actores && media.actores.length > 0 && (
        <section className="max-w-[1400px] mx-auto px-4 sm:px-6 lg:px-12 mt-12">
          <h2 className="text-white text-xl font-semibold mb-5">
            Reparto principal
          </h2>
          <div className="flex gap-5 overflow-x-auto pb-4"
               style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}>
            {media.actores.map((actor) => (
              <TarjetaActor key={actor.id} actor={actor} />
            ))}
          </div>
        </section>
      )}

      {/* ═══ RECOMENDACIONES ═══ */}
      <section className="max-w-[1400px] mx-auto px-4 sm:px-6 lg:px-12 mt-12 pb-20">
        <h2 className="text-white text-xl font-semibold mb-2">
          Si te gustó esta, también te recomendamos...
        </h2>
        <p className="text-texto-apagado text-sm mb-5">
          Basado en recomendaciones de TMDB para <span className="text-texto">{media.titulo}</span>
        </p>

        {similaresLoading ? (
          <div className="py-8">
            <Loader texto="Buscando recomendaciones..." />
          </div>
        ) : similares && similares.length > 0 ? (
          <div className="flex gap-4 overflow-x-auto pb-4"
               style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}>
            {similares.map((s) => (
              <TarjetaRecomendacion key={s.tmdb_id} similar={s} />
            ))}
          </div>
        ) : (
          <p className="text-texto-apagado text-sm py-8">
            No se encontraron recomendaciones para este título.
          </p>
        )}
      </section>

    </div>
  )
}


/**
 * InfoTecnica — Cuadrícula con detalles del archivo local.
 * Formato, codec de vídeo/audio, tamaño, resolución.
 */
function InfoTecnica({ media, esSerie }) {
  const items = []

  if (media.formato) items.push({ icono: FileVideo, label: 'Formato', valor: media.formato.toUpperCase() })
  if (media.codec_video) items.push({ icono: Film, label: 'Vídeo', valor: media.codec_video })
  if (media.codec_audio) items.push({ icono: Volume2, label: 'Audio', valor: media.codec_audio })
  if (media.tamanio_gb) items.push({ icono: HardDrive, label: 'Tamaño', valor: formatearTamanio(media.tamanio_gb) })
  if (media.resolucion) items.push({ icono: Layers, label: 'Resolución', valor: media.resolucion })
  if (!esSerie && media.duracion_minutos) items.push({ icono: Clock, label: 'Duración', valor: formatearDuracion(media.duracion_minutos) })

  if (items.length === 0) return null

  return (
    <div>
      <h3 className="text-white text-sm font-semibold uppercase tracking-wider mb-3">
        Información del archivo
      </h3>
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
        {items.map(({ icono: Icono, label, valor }) => (
          <div key={label}
               className="bg-white/5 border border-white/10 rounded-lg px-4 py-3
                          hover:border-white/20 transition-colors">
            <div className="flex items-center gap-2 mb-1">
              <Icono size={14} className="text-texto-apagado" />
              <span className="text-texto-apagado text-xs uppercase tracking-wide">{label}</span>
            </div>
            <span className="text-white text-sm font-medium">{valor}</span>
          </div>
        ))}
      </div>
    </div>
  )
}


/** Pantalla de error */
function PantallaError() {
  return (
    <div className="min-h-screen bg-fondo flex items-center justify-center">
      <div className="text-center">
        <p className="text-texto-secundario text-lg mb-4">
          No se pudo cargar el contenido solicitado.
        </p>
        <a href="/" className="text-acento hover:underline">
          Volver al inicio
        </a>
      </div>
    </div>
  )
}
