import type { ReactNode } from 'react'
import { Ayuda } from '@/components/Ayuda'
import { Barra } from '@/components/Panel'
import { Tarjeta } from '@/components/Tarjeta'
import { claseDeTono } from '@/components/tono'
import { fmtDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { useMeta } from '@/shell/hooks/datos/useMeta'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'
import type { Pasivo } from '@/types'
import { openPasivoAdelantoFormById, openPasivoFormById, openPasivoPayFormById } from './forms/openers'
import { TEXTOS } from '@/lib/textos'

const miniLabel = 'text-xs text-muted-foreground'
const miniValue = 'text-small font-semibold'

function alineacionDeColumna(i: number, total: number) {
  if (i === 0) return { texto: undefined, ayuda: 'izquierda' } as const
  return i === total - 1 ? ({ texto: 'text-right', ayuda: 'derecha' } as const) : ({ texto: 'text-center', ayuda: 'centro' } as const)
}

function useAcciones(d: Pasivo) {
  const ctx = useOpenerCtx()
  const modos = useMeta().modos_pago
  const pagos = modos
    .filter((m) => d.modos_disponibles.includes(m.value))
    .map((m) => ({ label: m.label, onClick: () => openPasivoPayFormById(ctx, d.id, m.value) }))
  return {
    pagos,
    editar: { label: TEXTOS.comun.editar, onClick: () => openPasivoFormById(ctx, d.id) },
    adelanto: { label: TEXTOS.pasivo.adelanto, onClick: () => openPasivoAdelantoFormById(ctx, d.id) },
  }
}

function Detalle({ children }: { children: ReactNode }) {
  return <div className="mb-2 text-xs text-muted-foreground">{children}</div>
}

function Saldo({ d }: { d: Pasivo }) {
  const { saldo_texto, saldo_nota, saldo_tono } = d.frases
  const tono = claseDeTono(saldo_tono).texto
  return (
    <div>
      <div className={cn('text-2xl font-semibold leading-none tracking-tight', tono)}>{saldo_texto}</div>
      {saldo_nota && <div className={cn('mt-1 text-xs font-medium', tono)}>{saldo_nota}</div>}
    </div>
  )
}

export function PrestamoCard({ d }: { d: Pasivo }) {
  const frases = d.frases
  const { pagos, editar } = useAcciones(d)
  const [principal, ...resto] = pagos
  return (
    <Tarjeta
      className="pasivo-card"
      nombre={d.nombre}
      insignia={frases.meses_restantes_texto ? <span className="rounded-full bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground">{frases.meses_restantes_texto}</span> : undefined}
      principal={principal}
      otras={[...resto, editar]}
    >
      <Detalle>{frases.detalle}</Detalle>
      <div className="flex items-baseline justify-between gap-3">
        <Saldo d={d} />
        <div className="text-small font-medium text-muted-foreground">{frases.progreso_texto}</div>
      </div>
      <div className="mt-3">
        <Barra pct={d.progreso_pct} className={claseDeTono(d.tono_progreso).fondo} />
      </div>
      <div className="mt-2 flex justify-between gap-1">
        {frases.columnas.map((c, i) => {
          const alineacion = alineacionDeColumna(i, frases.columnas.length)
          return (
            <div key={c.etiqueta} className={alineacion.texto}>
              <div className={miniLabel}>{c.etiqueta}</div>
              <div className={cn(miniValue, c.tono && claseDeTono(c.tono).texto)}>
                {c.texto}
                {c.ayuda && <Ayuda texto={c.ayuda} lado={alineacion.ayuda} />}
              </div>
            </div>
          )
        })}
      </div>
      {d.proxima_cuota ? (
        <div className="mt-2 text-xs text-muted-foreground">
          {TEXTOS.pasivo.label_proxima_cuota}: <strong className="text-foreground">{fmtDate(d.proxima_cuota)}</strong>
        </div>
      ) : null}
    </Tarjeta>
  )
}

export function TarjetaCard({ d }: { d: Pasivo }) {
  const { pagos, editar, adelanto } = useAcciones(d)
  const [principal, ...resto] = pagos
  return (
    <Tarjeta
      className="pasivo-card"
      nombre={d.nombre}
      insignia={
        <span className="flex items-center rounded-md bg-muted p-1">
          <img src={d.icono_url} width="20" height="20" alt={d.franquicia || TEXTOS.pasivo.tarjeta} />
        </span>
      }
      principal={principal}
      otras={[...resto, adelanto, editar]}
    >
      <Detalle>{d.frases.detalle}</Detalle>
      <Saldo d={d} />
      {d.tiene_cupo && (
        <>
          <div className="mt-3">
            <Barra pct={d.uso_pct} className={claseDeTono(d.tono_uso).fondo} />
          </div>
          <div className="mt-2 text-small text-muted-foreground">
            Disponible: <strong className="text-foreground">{d.frases.disponible_texto}</strong>
          </div>
        </>
      )}
      {d.frases.intereses_texto && (
        <div className="mt-1 text-small text-muted-foreground">
          Intereses pagados: <strong className="text-pasivos">{d.frases.intereses_texto}</strong>
          <Ayuda texto={d.frases.intereses_ayuda} lado="centro" />
        </div>
      )}
    </Tarjeta>
  )
}

export function Terminada({ d }: { d: Pasivo }) {
  const { cop } = useMoneda()
  const frases = d.frases
  const { editar } = useAcciones(d)
  return (
    <Tarjeta
      className="pasivo-card"
      nombre={d.nombre}
      insignia={<span className="rounded-full bg-inversiones/15 px-2 py-0.5 text-xs font-medium text-inversiones-text">{frases.saldada_badge}</span>}
      principal={{ ...editar, label: TEXTOS.pasivo.ver_editar }}
    >
      <Detalle>{frases.detalle}</Detalle>
      <div className="text-xl font-semibold leading-none tracking-tight">{cop(d.monto_inicial)}</div>
      <div className="mt-1 text-small text-muted-foreground">{frases.capital_pagado_texto}</div>
      {frases.intereses_saldada_texto && <div className="mt-1 text-small text-pasivos">{frases.intereses_saldada_texto}</div>}
    </Tarjeta>
  )
}
