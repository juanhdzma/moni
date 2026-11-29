import type { ReactNode } from 'react'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { Skeleton } from './Skeleton'

export function EsperaMeta({ children }: { children: ReactNode }) {
  return useMeta() ? children : <Skeleton className="h-40 w-full" role="status" aria-label="Cargando" />
}
