import type { ReactNode } from 'react'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { claseDeTono } from '@/components/tono'
import { Panel } from '@/components/Panel'
import { Skeleton } from '@/components/Skeleton'
import { cn } from '@/lib/utils'
import type { Tono } from '@/types'

export const CLASE_GRILLA = 'grid gap-3 md:grid-cols-2 lg:grid-cols-3'
export const CLASE_MINI_TARJETA = 'flex flex-col rounded-2xl border p-5'
export const CLASE_VALOR_GRANDE = 'mt-1 text-2xl font-semibold tracking-tight text-inversiones-text'

export function Seccion({
  id,
  titulo,
  tono,
  total,
  error,
  children,
}: {
  id: string
  titulo: string
  tono: Tono
  total: number | undefined
  error: string | null
  children: ReactNode
}) {
  const { cop } = useMoneda()
  return (
    <Panel
      id={id}
      titulo={titulo}
      error={error}
      extra={total !== undefined && <span className={cn('text-body font-semibold', claseDeTono(tono).texto)}>{cop(total)}</span>}
    >
      {total === undefined ? <Skeleton className="h-32" /> : <div className="space-y-3">{children}</div>}
    </Panel>
  )
}
