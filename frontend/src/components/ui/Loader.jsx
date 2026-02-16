/**
 * Loader — Spinner de carga centrado.
 */
export default function Loader({ texto = 'Cargando...', className = '' }) {
  return (
    <div className={`flex flex-col items-center justify-center py-20 ${className}`}>
      <div className="w-10 h-10 border-3 border-gray-700 border-t-acento rounded-full animate-spin mb-4" />
      <p className="text-texto-apagado text-sm">{texto}</p>
    </div>
  )
}
