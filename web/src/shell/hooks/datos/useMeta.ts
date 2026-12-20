import { useCallback, useEffect, useState } from 'react'
import { cargarMeta } from '@/lib/api'
import { errMsg } from '@/lib/format'
import type { Meta } from '@/types'

let resuelta: Meta | null = null
let pendiente: Promise<Meta> | null = null

export function cargarMetaUnaVez(): Promise<Meta> {
  pendiente ??= cargarMeta().then(
    (meta) => (resuelta = meta),
    (err: unknown) => {
      pendiente = null
      throw err
    },
  )
  return pendiente
}

export function useCargaMeta() {
  const [meta, setMeta] = useState<Meta | null>(resuelta)
  const [error, setError] = useState<string | null>(null)
  const [intento, setIntento] = useState(0)
  useEffect(() => {
    let vigente = true
    cargarMetaUnaVez().then(
      (m) => vigente && setMeta(m),
      (err: unknown) => vigente && setError(errMsg(err)),
    )
    return () => {
      vigente = false
    }
  }, [intento])
  const reintentar = useCallback(() => {
    setError(null)
    setIntento((n) => n + 1)
  }, [])
  return { meta, error, reintentar }
}

export function useMeta(): Meta {
  if (!resuelta) throw new Error('useMeta fuera de EsperaMeta')
  return resuelta
}
