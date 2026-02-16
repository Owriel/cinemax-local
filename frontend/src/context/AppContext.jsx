// Contexto: AppContext
// TODO: Implementar - Contexto global de la aplicación para estado compartido

import { createContext } from 'react'

export const AppContext = createContext()

export function AppProvider({ children }) {
  // TODO: Implementar estado global
  return (
    <AppContext.Provider value={{}}>
      {children}
    </AppContext.Provider>
  )
}
