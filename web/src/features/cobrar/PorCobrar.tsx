import { useId } from 'react'
import { AccionesTarjeta } from '@/components/AccionesTarjeta'
import { CLASE_GRILLA, CLASE_MINI_TARJETA, Seccion } from '@/components/Seccion'
import { cargarResumenPorCobrar } from '@/lib/api'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import type { PorCobrar as Fila } from '@/types'
import { openCobroFormById, openPorCobrarFormById, openPrestarFormById } from './forms/openers'
import { TEXTOS } from '@/lib/textos'

function CobrarCard({ fila }: { fila: Fila }) {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()
  const { textos } = fila
  const nombreId = useId()

  return (
    <article className={`cobrar-card ${CLASE_MINI_TARJETA}`}>
      <div className="flex items-start justify-between gap-3">
        <h3 id={nombreId} className="min-w-0 truncate text-body font-semibold">{fila.nombre}</h3>
        <span className="shrink-0 text-sm text-muted-foreground">{textos.progreso}</span>
      </div>
      <div className="text-xs text-muted-foreground">{textos.detalle}</div>
      <div className="mt-1 text-2xl font-semibold tracking-tight text-inversiones-text">{cop(fila.saldo_actual)}</div>
      <div className="mt-0.5 text-sm text-muted-foreground">{textos.cobrado}</div>
      {textos.fecha_cobro && <div className="mt-0.5 text-xs text-muted-foreground">{textos.fecha_cobro}</div>}
      <AccionesTarjeta
        descritoPor={nombreId}
        principal={<button type="button" className="btn btn-accent btn-sm flex-1" onClick={() => openCobroFormById(ctx, fila.id)}>{TEXTOS.por_cobrar.guardar_cobro}</button>}
        otras={[
          { label: '+ Prestar', onClick: () => openPrestarFormById(ctx, fila.id) },
          { label: 'Editar', onClick: () => openPorCobrarFormById(ctx, fila.id) },
        ]}
      />
    </article>
  )
}

export function PorCobrar() {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()
  const { data, error } = useVista('por-cobrar', cargarResumenPorCobrar, DEPENDENCIAS_DE_VISTA.resumenPorCobrar)

  if (data && !data.items.length && !data.terminados.length) return null

  return (
    <Seccion id="seccion-por-cobrar" titulo="Me deben" tono="cartera" total={data?.total_actual} error={error}>
      <div id="por-cobrar-grid" className={CLASE_GRILLA}>
        {data?.items.map((f) => <CobrarCard key={f.id} fila={f} />)}
      </div>
      {data && data.terminados.length > 0 && (
        <details className="text-sm">
          <summary className="cursor-pointer py-1 text-muted-foreground">{data.titulo_terminados}</summary>
          <ul className="divide-y">
            {data.terminados.map((f) => (
              <li key={f.id} className="flex items-center justify-between gap-3 py-2">
                <span className="min-w-0 truncate">
                  {f.nombre} <span className="text-muted-foreground">· {f.textos.detalle}</span>
                </span>
                <span className="flex items-center gap-2">
                  <span className="text-muted-foreground">{cop(f.saldo_actual)}</span>
                  <button type="button" className="btn btn-dim btn-sm" onClick={() => openPorCobrarFormById(ctx, f.id)}>Editar</button>
                </span>
              </li>
            ))}
          </ul>
        </details>
      )}
    </Seccion>
  )
}
