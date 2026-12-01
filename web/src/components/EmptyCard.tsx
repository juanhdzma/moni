import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'

interface Props {
  titulo: string
  texto?: ReactNode
  className?: string
}

export function EmptyCard({ titulo, texto, className }: Props) {
  return (
    <div className={cn('empty flex flex-col items-center gap-1 py-6 text-center', className)}>
      <div className="text-sm font-semibold">{titulo}</div>
      {texto && <div className="text-sm text-muted-foreground">{texto}</div>}
    </div>
  )
}
