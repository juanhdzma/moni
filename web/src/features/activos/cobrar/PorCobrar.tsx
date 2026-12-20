import { CLASE_GRILLA, CLASE_VALOR_GRANDE, Seccion } from '@/components/Seccion'
import { Tarjeta } from '@/components/Tarjeta'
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

  return (
    <Tarjeta
      className="cobrar-card"
      nombre={fila.nombre}
      insignia={<span className="text-sm text-muted-foreground">{textos.progreso}</span>}
      principal={{ label: TEXTOS.por_cobrar.guardar_cobro, onClick: () => openCobroFormById(ctx, fila.id) }}
      otras={[
        { label: TEXTOS.por_cobrar.prestar, onClick: () => openPrestarFormById(ctx, fila.id) },
        { label: TEXTOS.comun.editar, onClick: () => openPorCobrarFormById(ctx, fila.id) },
      ]}
    >
      <div className="text-xs text-muted-foreground">{textos.detalle}</div>
      <div className={CLASE_VALOR_GRANDE}>{cop(fila.saldo_actual)}</div>
      <div className="mt-0.5 text-sm text-muted-foreground">{textos.cobrado}</div>
      {textos.fecha_cobro && <div className="mt-0.5 text-xs text-muted-foreground">{textos.fecha_cobro}</div>}
    </Tarjeta>
  )
}

export function PorCobrar() {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()
  const { data, error } = useVista('por-cobrar', cargarResumenPorCobrar, DEPENDENCIAS_DE_VISTA.resumenPorCobrar)

  if (data && !data.items.length && !data.terminados.length) return null

  return (
    <Seccion id="seccion-por-cobrar" titulo={TEXTOS.por_cobrar.seccion} tono="cartera" total={data?.total_actual} error={error}>
      <ul id="por-cobrar-grid" className={CLASE_GRILLA}>
        {data?.items.map((f) => <CobrarCard key={f.id} fila={f} />)}
      </ul>
      {data && data.terminados.length > 0 && (
        <details className="text-sm">
          <summary className="cursor-pointer py-1 text-muted-foreground max-sm:min-h-11 max-sm:py-3">{data.titulo_terminados}</summary>
          <ul className="divide-y">
            {data.terminados.map((f) => (
              <li key={f.id} className="flex items-center justify-between gap-3 py-2">
                <span className="min-w-0 truncate">
                  {f.nombre} <span className="text-muted-foreground">· {f.textos.detalle}</span>
                </span>
                <span className="flex items-center gap-2">
                  <span className="text-muted-foreground">{cop(f.saldo_actual)}</span>
                  <button type="button" className="btn btn-dim btn-sm" onClick={() => openPorCobrarFormById(ctx, f.id)}>{TEXTOS.comun.editar}</button>
                </span>
              </li>
            ))}
          </ul>
        </details>
      )}
    </Seccion>
  )
}
