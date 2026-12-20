import { useCallback, useState } from 'react'
import { useVista } from '@/shell/hooks/datos/useVista'
import { useStatus } from '@/shell/hooks/formulario/useStatus'

export function useListaRefrescable<T>(clave: string, cargar: () => Promise<T>, variante: string | number = '') {
  const [refresco, setRefresco] = useState(0)
  const status = useStatus()
  const vista = useVista(`${clave}:${variante}:${refresco}`, cargar, [], true)
  const refrescar = useCallback(() => setRefresco((n) => n + 1), [])
  return { ...vista, status, refrescar }
}
