import { Routes, Route } from 'react-router-dom'
import Navbar from './components/layout/Navbar'
import Inicio from './pages/Inicio'
import Peliculas from './pages/Peliculas'
import Series from './pages/Series'
import Detalle from './pages/Detalle'
import Busqueda from './pages/Busqueda'
import Configuracion from './pages/Configuracion'

function App() {
  return (
    <div className="min-h-screen bg-fondo">
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<Inicio />} />
          <Route path="/peliculas" element={<Peliculas />} />
          <Route path="/series" element={<Series />} />
          <Route path="/detalle/:tipo/:id" element={<Detalle />} />
          <Route path="/busqueda" element={<Busqueda />} />
          <Route path="/configuracion" element={<Configuracion />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
