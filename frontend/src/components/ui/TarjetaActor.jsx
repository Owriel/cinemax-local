/**
 * TarjetaActor — Tarjeta circular con foto, nombre y personaje.
 * Estilo premium con hover sutil y fallback para actores sin foto.
 */
import { User } from 'lucide-react'
import { urlFotoActor } from '../../services/api'

export default function TarjetaActor({ actor }) {
  const foto = urlFotoActor(actor.foto_path)

  return (
    <div className="flex-shrink-0 w-[120px] text-center group">
      {/* Foto circular */}
      <div className="w-[100px] h-[100px] mx-auto mb-2 rounded-full overflow-hidden
                      ring-2 ring-transparent group-hover:ring-acento/50 transition-all duration-300">
        {foto ? (
          <img
            src={foto}
            alt={actor.nombre}
            className="w-full h-full object-cover"
            loading="lazy"
          />
        ) : (
          <div className="w-full h-full bg-fondo-card flex items-center justify-center">
            <User size={36} className="text-texto-apagado" />
          </div>
        )}
      </div>

      {/* Nombre */}
      <p className="text-texto text-sm font-medium leading-tight truncate">
        {actor.nombre}
      </p>

      {/* Personaje */}
      {actor.personaje && (
        <p className="text-texto-apagado text-xs leading-tight mt-0.5 truncate">
          {actor.personaje}
        </p>
      )}
    </div>
  )
}
