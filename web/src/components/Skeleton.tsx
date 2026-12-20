import { TEXTOS } from '@/lib/textos'
import type { HTMLAttributes } from 'react'
import { cn } from '@/lib/utils'

export function Skeleton({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn('skeleton animate-pulse rounded-md bg-muted', className)} {...props} />
}

export function Cargando({ className }: { className?: string }) {
  return <Skeleton className={cn('h-10 w-full', className)} role="status" aria-label={TEXTOS.a11y.cargando} />
}
