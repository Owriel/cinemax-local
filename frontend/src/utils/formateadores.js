/** Utilidades de formateo */

/** 120 → "2h 00min" */
export function formatearDuracion(minutos) {
  if (!minutos) return ''
  const h = Math.floor(minutos / 60)
  const m = minutos % 60
  if (h === 0) return `${m}min`
  return `${h}h ${m.toString().padStart(2, '0')}min`
}

/** 2.45 → "2.5 GB" */
export function formatearTamanio(gb) {
  if (!gb) return ''
  return `${gb.toFixed(1)} GB`
}

/** 7.856 → "7.9" */
export function formatearValoracion(val) {
  if (!val) return '—'
  return val.toFixed(1)
}

/** 2021 → "2021" o null → "" */
export function formatearAnio(anio) {
  return anio ? String(anio) : ''
}

/** ["Acción", "Thriller"] → "Acción · Thriller" */
export function formatearGeneros(generos) {
  if (!generos || generos.length === 0) return ''
  return generos.map(g => g.nombre || g).join(' · ')
}

/** Truncar texto a N caracteres */
export function truncar(texto, max = 200) {
  if (!texto) return ''
  if (texto.length <= max) return texto
  return texto.substring(0, max).trimEnd() + '...'
}
