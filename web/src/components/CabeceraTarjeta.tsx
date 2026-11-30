import type { ReactNode } from 'react'
import { Desactualizado } from './Ayuda'
import { TEXTOS } from '@/lib/textos'

interface Props {
  nombre: string
  nombreId: string
  desactualizado: boolean
  como?: 'div' | 'h3'
  children: ReactNode
}

export function CabeceraTarjeta({ nombre, nombreId, desactualizado, como: Nombre = 'div', children }: Props) {
  return (
    <div className="flex items-start justify-between gap-3">
      <Nombre id={nombreId} className="inv-name min-w-0 truncate text-body font-semibold">{nombre}</Nombre>
      <div className="flex shrink-0 items-center gap-1">
        {desactualizado && <Desactualizado texto={TEXTOS.desactualizado} />}
        {children}
      </div>
    </div>
  )
}
