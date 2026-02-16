/**
 * BadgeCalidad — Etiqueta visual de resolución (4K, 1080p, 720p).
 */
import { COLORES_CALIDAD } from '../../utils/constantes'

export default function BadgeCalidad({ calidad, className = '' }) {
  if (!calidad) return null

  const colores = COLORES_CALIDAD[calidad] || 'bg-gray-600 text-white'

  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-bold tracking-wide uppercase ${colores} ${className}`}
    >
      {calidad}
    </span>
  )
}
