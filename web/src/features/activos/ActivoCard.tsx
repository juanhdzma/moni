import { useId } from 'react'
import { Monto } from '@/components/Monto'
import { CabeceraTarjeta } from '@/components/CabeceraTarjeta'
import { AccionesTarjeta } from '@/components/AccionesTarjeta'
import { CLASE_MINI_TARJETA } from '@/components/Seccion'
import { pct } from '@/lib/format'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import type { Activo } from '@/types'
import { openActivoFormById, openActivoSellFormById, openActivoUpdateFormById } from './forms/openers'

export function ActivoCard({ activo: a }: { activo: Activo }) {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()
  const nombreId = useId()

  return (
    <article className={`asset-card ${CLASE_MINI_TARJETA}`}>
      <CabeceraTarjeta nombre={a.nombre} nombreId={nombreId} desactualizado={a.desactualizado} como="h3">
        <Monto valor={a.cambio_pct} tono={a.cambio_tono} signo={a.cambio_signo} formato={pct} sufijo="%" chip className="rounded-full px-2 py-0.5 text-xs font-medium" />
      </CabeceraTarjeta>
      <div className="mt-1 text-2xl font-semibold tracking-tight text-inversiones-text">{cop(a.valor_actual)}</div>
      <div className="mt-0.5 flex items-baseline justify-between text-sm">
        <span className="text-muted-foreground">{a.textos.compra}</span>
        <Monto valor={a.cambio} tono={a.cambio_tono} signo={a.cambio_signo} className="font-semibold" />
      </div>
      {a.textos.desde && <div className="mt-0.5 text-xs text-muted-foreground">{a.textos.desde}</div>}
      <AccionesTarjeta
        descritoPor={nombreId}
        principal={<button type="button" className="btn btn-accent btn-sm flex-1" onClick={() => openActivoUpdateFormById(ctx, a.id)}>Actualizar valor</button>}
        otras={[
          { label: 'Vender', onClick: () => openActivoSellFormById(ctx, a.id), peligro: true },
          { label: 'Editar', onClick: () => openActivoFormById(ctx, a.id) },
        ]}
      />
    </article>
  )
}
