/**
 * Navbar — Barra de navegación principal.
 * Transparente arriba, se oscurece al hacer scroll.
 * Incluye logo, enlaces de navegación y buscador.
 */
import { useState, useEffect } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { Search, X, Film, Settings, Home } from 'lucide-react'

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false)
  const [busquedaAbierta, setBusquedaAbierta] = useState(false)
  const [textoBusqueda, setTextoBusqueda] = useState('')
  const navigate = useNavigate()
  const location = useLocation()

  // Detectar scroll para cambiar el fondo
  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 50)
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  const handleBuscar = (e) => {
    e.preventDefault()
    if (textoBusqueda.trim()) {
      navigate(`/busqueda?q=${encodeURIComponent(textoBusqueda.trim())}`)
      setBusquedaAbierta(false)
    }
  }

  const esActivo = (ruta) => location.pathname === ruta

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-500 ${
        scrolled
          ? 'bg-fondo/95 backdrop-blur-md shadow-lg shadow-black/20'
          : 'bg-gradient-to-b from-black/80 to-transparent'
      }`}
    >
      <div className="max-w-[1800px] mx-auto px-4 sm:px-6 lg:px-12">
        <div className="flex items-center justify-between h-16">

          {/* Logo */}
          <Link to="/" className="flex items-center gap-2 flex-shrink-0">
            <div className="w-8 h-8 bg-acento rounded-md flex items-center justify-center">
              <span className="text-white font-bold text-sm">CM</span>
            </div>
            <span className="text-white font-semibold text-lg hidden sm:block tracking-tight">
              CineMax
            </span>
          </Link>

          {/* Enlaces de navegación */}
          <div className="hidden md:flex items-center gap-1 ml-8">
            <NavLink to="/" activo={esActivo('/')}>
              <Home size={16} />
              <span>Inicio</span>
            </NavLink>
            <NavLink to="/peliculas" activo={esActivo('/peliculas')}>
              <Film size={16} />
              <span>Películas</span>
            </NavLink>
            <NavLink to="/series" activo={esActivo('/series')}>
              <Film size={16} />
              <span>Series</span>
            </NavLink>
          </div>

          {/* Buscador + Config */}
          <div className="flex items-center gap-3">

            {/* Buscador expandible */}
            <form onSubmit={handleBuscar} className="relative flex items-center">
              {busquedaAbierta ? (
                <div className="flex items-center bg-fondo-card border border-gray-700 rounded-full overflow-hidden animate-fade-in">
                  <input
                    type="text"
                    value={textoBusqueda}
                    onChange={(e) => setTextoBusqueda(e.target.value)}
                    placeholder="Buscar título, actor..."
                    className="bg-transparent text-texto text-sm px-4 py-2 w-48 sm:w-64 outline-none placeholder-texto-apagado"
                    autoFocus
                  />
                  <button
                    type="button"
                    onClick={() => { setBusquedaAbierta(false); setTextoBusqueda('') }}
                    className="p-2 text-texto-secundario hover:text-white transition-colors"
                  >
                    <X size={16} />
                  </button>
                </div>
              ) : (
                <button
                  type="button"
                  onClick={() => setBusquedaAbierta(true)}
                  className="p-2 text-texto-secundario hover:text-white transition-colors"
                >
                  <Search size={20} />
                </button>
              )}
            </form>

            {/* Botón configuración */}
            <Link
              to="/configuracion"
              className="p-2 text-texto-secundario hover:text-white transition-colors"
            >
              <Settings size={20} />
            </Link>
          </div>

        </div>
      </div>
    </nav>
  )
}


/** Enlace de navegación reutilizable */
function NavLink({ to, activo, children }) {
  return (
    <Link
      to={to}
      className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm transition-all ${
        activo
          ? 'text-white bg-white/10 font-medium'
          : 'text-texto-secundario hover:text-white hover:bg-white/5'
      }`}
    >
      {children}
    </Link>
  )
}
