import { Monto } from '@/components/Monto'
import { CLASE_VALOR_GRANDE } from '@/components/Seccion'
import { Tarjeta } from '@/components/Tarjeta'
import { pct } from '@/lib/format'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import type { Activo } from '@/types'
import { openActivoFormById, openActivoSellFormById, openActivoUpdateFormById } from './forms/openers'
import { TEXTOS } from '@/lib/textos'

export function ActivoCard({ activo: a }: { activo: Activo }) {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()

  return (
    <Tarjeta
      className="asset-card"
      nombre={a.nombre}
      desactualizado={a.desactualizado}
      insignia={<Monto valor={a.cambio_pct} tono={a.cambio_tono} signo={a.cambio_signo} formato={pct} sufijo="%" chip className="rounded-full px-2 py-0.5 text-xs font-medium" />}
      principal={{ label: TEXTOS.activo.actualizar_valor, onClick: () => openActivoUpdateFormById(ctx, a.id) }}
      otras={[
        { label: TEXTOS.activo.vender, onClick: () => openActivoSellFormById(ctx, a.id), peligro: true },
        { label: TEXTOS.comun.editar, onClick: () => openActivoFormById(ctx, a.id) },
      ]}
    >
      <div className={CLASE_VALOR_GRANDE}>{cop(a.valor_actual)}</div>
      <div className="mt-0.5 flex items-baseline justify-between text-sm">
        <span className="text-muted-foreground">{a.textos.compra}</span>
        <Monto valor={a.cambio} tono={a.cambio_tono} signo={a.cambio_signo} className="font-semibold" />
      </div>
      {a.textos.desde && <div className="mt-0.5 text-xs text-muted-foreground">{a.textos.desde}</div>}
    </Tarjeta>
  )
}
