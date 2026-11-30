import { TrendingUp } from 'lucide-react'
import { AccionesTarjeta } from '@/components/AccionesTarjeta'
import { CabeceraTarjeta } from '@/components/CabeceraTarjeta'
import { EmptyCard } from '@/components/EmptyCard'
import { Monto } from '@/components/Monto'
import { CLASE_GRILLA, CLASE_MINI_TARJETA, Seccion } from '@/components/Seccion'
import { cargarResumenInversiones } from '@/lib/api'
import { pct } from '@/lib/format'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import { useVista } from '@/shell/hooks/datos/useVista'
import { DEPENDENCIAS_DE_VISTA } from '@/shell/invalidacion'
import type { Inversion, TextoVacio } from '@/types'
import {
  openInvAddMoreFormById,
  openInvFormById,
  openInvRetirarFormById,
  openInvUpdateValueFormById,
  openInvYieldFormById,
} from './forms/openers'

function InvCard({ inv }: { inv: Inversion }) {
  const { cop } = useMoneda()
  const ctx = useOpenerCtx()
  const nextPago = inv.proximo_pago?.texto ?? null
  const rendimiento = inv.accion_principal === 'rendimiento'

  return (
    <li className={`inv-card ${CLASE_MINI_TARJETA}`}>
      <CabeceraTarjeta nombre={inv.nombre} desactualizado={inv.desactualizado} como="h3">
        <Monto valor={inv.ganancia_pct} tono={inv.ganancia_tono} signo={inv.ganancia_signo} formato={pct} sufijo="%" className="text-sm font-semibold" />
      </CabeceraTarjeta>
      {inv.texto_tasa && (
        <div className="text-xs text-muted-foreground">
          {inv.texto_tasa}
          {nextPago ? (
            <>
              {' · '}
              <strong className="font-semibold text-foreground">{nextPago}</strong>
            </>
          ) : null}
        </div>
      )}
      <div className="mt-1 text-2xl font-semibold tracking-tight text-inversiones-text">{cop(inv.valor_actual)}</div>
      <div className="mt-0.5 flex items-center justify-between gap-3 text-sm">
        <span className="text-muted-foreground">{inv.textos.invertido}</span>
        <Monto valor={inv.ganancia} tono={inv.ganancia_tono} signo={inv.ganancia_signo} className="font-semibold" />
      </div>
      {inv.textos.desde && <div className="mt-0.5 text-xs text-muted-foreground">{inv.textos.desde}</div>}
      <AccionesTarjeta
        principal={
          <button type="button" className="btn btn-accent btn-sm flex-1" onClick={() => (rendimiento ? openInvYieldFormById : openInvUpdateValueFormById)(ctx, inv.id)}>
            {rendimiento ? 'Rendimiento' : 'Actualizar'}
          </button>
        }
        otras={[
          { label: '+ Más', onClick: () => openInvAddMoreFormById(ctx, inv.id) },
          { label: 'Retirar', onClick: () => openInvRetirarFormById(ctx, inv.id), peligro: true },
          { label: 'Editar', onClick: () => openInvFormById(ctx, inv.id) },
        ]}
      />
    </li>
  )
}

function Grupo({ id, titulo, filas, vacio }: { id: string; titulo: string; filas: Inversion[]; vacio: TextoVacio }) {
  return (
    <div>
      <h3 className="mb-1.5 px-1 text-xs font-semibold text-muted-foreground">{titulo}</h3>
      <ul id={id} className={`card-list ${CLASE_GRILLA}`}>
        {filas.length ? (
          filas.map((i) => <InvCard key={i.id} inv={i} />)
        ) : (
          <EmptyCard como="li" className="col-span-full" titulo={vacio.titulo} texto={vacio.texto} icono={<TrendingUp className="size-5" aria-hidden="true" />} />
        )}
      </ul>
    </div>
  )
}

export function Inversiones() {
  const { data, error } = useVista('inv-resumen', cargarResumenInversiones, DEPENDENCIAS_DE_VISTA.resumenInversiones)

  return (
    <Seccion id="seccion-inversiones" titulo="Inversiones" tono="inversiones" total={data?.total_actual} error={error}>
      {data && (
        <>
          <Grupo id="inv-grid-fija" titulo="Fijas" filas={data.fijas} vacio={data.texto_vacio_fijas} />
          <Grupo id="inv-grid-variable" titulo="Variables" filas={data.variables} vacio={data.texto_vacio_variables} />
        </>
      )}
    </Seccion>
  )
}
