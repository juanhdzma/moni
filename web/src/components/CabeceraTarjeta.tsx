import type { ReactNode } from 'react'
import { useData } from '@/shell/providers/DataProvider'
import { Desactualizado } from './Panel'

interface Props {
  nombre: string
  desactualizado: boolean
  como?: 'div' | 'h3'
  children: ReactNode
}

export function CabeceraTarjeta({ nombre, desactualizado, como: Nombre = 'div', children }: Props) {
  const { estado } = useData()
  return (
    <div className="flex items-start justify-between gap-3">
      <Nombre className="inv-name min-w-0 truncate text-body font-semibold">{nombre}</Nombre>
      <div className="flex shrink-0 items-center gap-1">
        {desactualizado && <Desactualizado texto={estado.desactualizado.texto} />}
        {children}
      </div>
    </div>
  )
}
