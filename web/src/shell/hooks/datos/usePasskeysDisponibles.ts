import { useEffect, useState } from 'react'
import { passkeysDisponibles } from '@/lib/seguridad/passkeys'

export function usePasskeysDisponibles(consultar = true): boolean {
  const [disponibles, setDisponibles] = useState(false)
  useEffect(() => {
    if (!consultar) return
    let vigente = true
    void passkeysDisponibles().then((ok) => {
      if (vigente) setDisponibles(ok)
    })
    return () => {
      vigente = false
    }
  }, [consultar])
  return disponibles
}
