import type { ReactNode } from 'react'
import { useCargaMeta } from '@/shell/hooks/datos/useMeta'
import { Cargando } from './Skeleton'
import { TEXTOS } from '@/lib/textos'

export function EsperaMeta({ children }: { children: ReactNode }) {
  const { meta, error, reintentar } = useCargaMeta()
  if (meta) return children
  if (!error) return <Cargando className="h-40" />
  return (
    <div role="alert" className="flex flex-col items-center gap-3 p-6 text-center text-sm">
      <p>{error}</p>
      <button type="button" className="btn btn-accent" onClick={reintentar}>
        {TEXTOS.comun.reintentar}
      </button>
    </div>
  )
}
