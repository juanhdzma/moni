import { TEXTOS } from '@/lib/textos'
import { useId, useRef, useState, type ReactNode } from 'react'
import { Ellipsis } from 'lucide-react'
import { Desactualizado } from '@/components/Ayuda'
import { CLASE_MINI_TARJETA } from '@/components/Seccion'
import { cn } from '@/lib/utils'

interface Accion {
  label: string
  onClick: () => void
  peligro?: boolean
}

interface Props {
  className: string
  nombre: string
  insignia?: ReactNode
  desactualizado?: string | null
  principal?: Accion
  otras?: Accion[]
  children: ReactNode
}

export function Tarjeta({ className, nombre, insignia, desactualizado, principal, otras = [], children }: Props) {
  const nombreId = useId()
  return (
    <li className={cn(CLASE_MINI_TARJETA, className)}>
      <div className="flex items-start justify-between gap-3">
        <h3 id={nombreId} className="min-w-0 truncate text-body font-semibold">{nombre}</h3>
        <div className="flex shrink-0 items-center gap-1">
          {desactualizado && <Desactualizado texto={desactualizado} />}
          {insignia}
        </div>
      </div>
      {children}
      <Acciones principal={principal} otras={otras} descritoPor={nombreId} />
    </li>
  )
}

function Acciones({ principal, otras, descritoPor }: { principal?: Accion; otras: Accion[]; descritoPor: string }) {
  const [abierto, setAbierto] = useState(false)
  const id = useId()
  const disparador = useRef<HTMLButtonElement>(null)
  const boton = (a: Accion, clase: string) => (
    <button key={a.label} type="button" aria-describedby={descritoPor} className={cn('btn btn-sm flex-1', clase, a.peligro && 'text-pasivos')} onClick={a.onClick}>
      {a.label}
    </button>
  )
  return (
    <div
      className="card-actions mt-auto pt-3"
      onKeyDown={(e) => {
        if (e.key !== 'Escape' || !abierto) return
        setAbierto(false)
        disparador.current?.focus()
      }}
      onBlur={(e) => {
        if (abierto && !e.currentTarget.contains(e.relatedTarget)) setAbierto(false)
      }}
    >
      <div className="flex gap-2">
        {principal && boton(principal, 'btn-accent')}
        {otras.length > 0 && (
          <button ref={disparador} type="button" className="btn btn-dim btn-sm" aria-label={TEXTOS.a11y.mas_acciones} aria-describedby={descritoPor} aria-expanded={abierto} aria-controls={id} onClick={() => setAbierto((v) => !v)}>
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
