import { useCallback, useRef } from 'react'

export type SinRepetir = (accion: () => Promise<unknown>, clave?: string) => Promise<void>

export function useSinRepetir(): SinRepetir {
  const enCurso = useRef(new Set<string>())
  return useCallback(async (accion: () => Promise<unknown>, clave = '') => {
    if (enCurso.current.has(clave)) return
    enCurso.current.add(clave)
    try {
      await accion()
    } finally {
      enCurso.current.delete(clave)
    }
  }, [])
}
