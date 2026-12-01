import { useId, useState, type ReactNode } from 'react'
import { Ellipsis } from 'lucide-react'
import { Desactualizado } from '@/components/Ayuda'
import { CLASE_MINI_TARJETA } from '@/components/Seccion'
import { TEXTOS } from '@/lib/textos'
import { cn } from '@/lib/utils'

interface Accion {
  label: string
  onClick: () => void
  peligro?: boolean
}

interface Props {
  como?: 'article' | 'li'
  className: string
  nombre: string
  insignia?: ReactNode
  desactualizado?: boolean
  principal?: Accion
  otras?: Accion[]
  children: ReactNode
}

export function Tarjeta({ como: Etiqueta = 'article', className, nombre, insignia, desactualizado = false, principal, otras = [], children }: Props) {
  const nombreId = useId()
  return (
    <Etiqueta className={cn(CLASE_MINI_TARJETA, className)}>
      <div className="flex items-start justify-between gap-3">
        <h3 id={nombreId} className="min-w-0 truncate text-body font-semibold">{nombre}</h3>
        <div className="flex shrink-0 items-center gap-1">
          {desactualizado && <Desactualizado texto={TEXTOS.desactualizado} />}
          {insignia}
        </div>
      </div>
      {children}
      <Acciones principal={principal} otras={otras} descritoPor={nombreId} />
    </Etiqueta>
  )
}

function Acciones({ principal, otras, descritoPor }: { principal?: Accion; otras: Accion[]; descritoPor: string }) {
  const [abierto, setAbierto] = useState(false)
  const id = useId()
  const boton = (a: Accion, clase: string) => (
    <button key={a.label} type="button" aria-describedby={descritoPor} className={cn('btn btn-sm flex-1', clase, a.peligro && 'text-pasivos')} onClick={a.onClick}>
      {a.label}
    </button>
  )
  return (
    <div className="card-actions mt-auto pt-3">
      <div className="flex gap-2">
        {principal && boton(principal, 'btn-accent')}
        {otras.length > 0 && (
          <button type="button" className="btn btn-dim btn-sm" aria-label="Más acciones" aria-describedby={descritoPor} aria-expanded={abierto} aria-controls={id} onClick={() => setAbierto((v) => !v)}>
            <Ellipsis className="size-4" aria-hidden="true" />
          </button>
        )}
      </div>
      {otras.length > 0 && (
        <div id={id} hidden={!abierto} className="mt-2">
          <div className="flex flex-wrap gap-2">{otras.map((a) => boton(a, 'btn-dim'))}</div>
        </div>
      )}
    </div>
  )
}
