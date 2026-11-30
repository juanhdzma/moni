import { useId, useState, type ReactNode } from 'react'
import { Ellipsis } from 'lucide-react'

export interface Accion {
  label: string
  onClick: () => void
  peligro?: boolean
}

export function AccionesTarjeta({ principal, otras, descritoPor }: { principal: ReactNode; otras: Accion[]; descritoPor: string }) {
  const [abierto, setAbierto] = useState(false)
  const id = useId()
  return (
    <div className="card-actions mt-auto pt-3">
      <div className="flex gap-2">
        {principal}
        <button type="button" className="btn btn-dim btn-sm" aria-label="Más acciones" aria-describedby={descritoPor} aria-expanded={abierto} aria-controls={id} onClick={() => setAbierto((v) => !v)}>
          <Ellipsis className="size-4" aria-hidden="true" />
        </button>
      </div>
      <div id={id} hidden={!abierto} className="mt-2">
        <div className="flex gap-2">
          {otras.map((a) => (
            <button key={a.label} type="button" className={`btn btn-dim btn-sm flex-1${a.peligro ? ' text-pasivos' : ''}`} onClick={a.onClick}>
              {a.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
