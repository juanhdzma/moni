import type { ReactNode } from 'react'
import { useCargaMeta } from '@/shell/hooks/datos/useMeta'
import { Skeleton } from './Skeleton'

export function EsperaMeta({ children }: { children: ReactNode }) {
  const { meta, error, reintentar } = useCargaMeta()
  if (meta) return children
  if (!error) return <Skeleton className="h-40 w-full" role="status" aria-label="Cargando" />
  return (
    <div role="alert" className="flex flex-col items-center gap-3 p-6 text-center text-sm">
      <p>{error}</p>
      <button type="button" className="btn btn-accent" onClick={reintentar}>
        Reintentar
      </button>
    </div>
  )
}
