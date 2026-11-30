import { useId, type ReactNode } from 'react'
import { Ayuda } from '@/components/Ayuda'
import { Barra } from '@/components/Panel'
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

interface ItemProps {
  nombre: string
  nombreId: string
  badge?: ReactNode
  sub: ReactNode
  children: ReactNode
  actions: ReactNode
  className?: string
}

function Item({ nombre, nombreId, badge, sub, children, actions, className }: ItemProps) {
  return (
    <div className={cn('rounded-2xl border p-5', className)}>
      <div className="flex items-start justify-between gap-2">
        <div id={nombreId} className="text-body font-semibold">{nombre}</div>
        {badge}
      </div>
      <div className="mb-2 text-xs text-muted-foreground">{sub}</div>
      {children}
      <div className="mt-4 flex flex-wrap gap-2">{actions}</div>
    </div>
  )
}

function BotonesPago({ d }: { d: Pasivo }) {
  const ctx = useOpenerCtx()
  const modos = (useMeta()?.modos_pago ?? []).filter((m) => d.modos_disponibles.includes(m.value))
  return (
    <>
      {modos.map((m, i) => (
        <button type="button" key={m.value} className={cn('btn btn-sm', i === 0 ? 'btn-accent flex-1' : 'btn-dim')} onClick={() => openPasivoPayFormById(ctx, d.id, m.value)}>
          {m.label}
        </button>
      ))}
    </>
  )
}

function BotonEditar({ id, nombreId, children = 'Editar', className }: { id: number; nombreId: string; children?: ReactNode; className?: string }) {
  const ctx = useOpenerCtx()
  return (
    <button type="button" aria-describedby={nombreId} className={cn('btn btn-dim btn-sm', className)} onClick={() => openPasivoFormById(ctx, id)}>
      {children}
    </button>
  )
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
  const nombreId = useId()
  return (
    <Item
      nombre={d.nombre}
      nombreId={nombreId}
      badge={frases.meses_restantes_texto ? <span className="shrink-0 rounded-full bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground">{frases.meses_restantes_texto}</span> : undefined}
      sub={frases.detalle}
      actions={
        <>
          <BotonesPago d={d} />
          <BotonEditar id={d.id} nombreId={nombreId} />
        </>
      }
    >
      <div className="flex items-baseline justify-between gap-3">
        <Saldo d={d} />
        <div className="text-small font-medium text-muted-foreground">{frases.progreso_texto}</div>
      </div>
      <div className="mt-3">
        <Barra pct={d.progreso_pct} className={claseDeTono(d.tono_progreso).fondo} />
      </div>
      <div className="mt-2 flex justify-between gap-1">
        {frases.columnas.map((c, i) => (
          <div key={c.etiqueta} className={i === 0 ? undefined : i === frases.columnas.length - 1 ? 'text-right' : 'text-center'}>
            <div className={miniLabel}>{c.etiqueta}</div>
            <div className={cn(miniValue, c.tono && claseDeTono(c.tono).texto)}>
              {c.texto}
              {c.ayuda && <Ayuda texto={c.ayuda} lado={i === 0 ? 'izquierda' : i === frases.columnas.length - 1 ? 'derecha' : 'centro'} />}
            </div>
          </div>
        ))}
      </div>
      {d.proxima_cuota ? (
        <div className="mt-2 text-xs text-muted-foreground">
          {TEXTOS.pasivo.label_proxima_cuota}: <strong className="text-foreground">{fmtDate(d.proxima_cuota)}</strong>
        </div>
      ) : null}
    </Item>
  )
}

export function TarjetaCard({ d }: { d: Pasivo }) {
  const ctx = useOpenerCtx()
  const nombreId = useId()
  return (
    <Item
      nombre={d.nombre}
      nombreId={nombreId}
      badge={
        <span className="flex shrink-0 items-center rounded-md bg-muted p-1">
          <img src={d.icono_url} width="20" height="20" alt={d.franquicia || 'Tarjeta'} />
        </span>
      }
      sub={d.frases.detalle}
      actions={
        <>
          <BotonesPago d={d} />
          <button type="button" className="btn btn-dim btn-sm" onClick={() => openPasivoAdelantoFormById(ctx, d.id)}>
            Adelanto
          </button>
          <BotonEditar id={d.id} nombreId={nombreId} />
        </>
      }
    >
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
    </Item>
  )
}

export function Terminada({ d }: { d: Pasivo }) {
  const { cop } = useMoneda()
  const frases = d.frases
  const nombreId = useId()
  return (
    <Item
      nombre={d.nombre}
      nombreId={nombreId}
      badge={<span className="shrink-0 rounded-full bg-inversiones/15 px-2 py-0.5 text-xs font-medium text-inversiones-text">{frases.saldada_badge}</span>}
      sub={frases.detalle}
      actions={<BotonEditar id={d.id} nombreId={nombreId} className="flex-1">Ver / Editar</BotonEditar>}
    >
      <div className="text-xl font-semibold leading-none tracking-tight">{cop(d.monto_inicial)}</div>
      <div className="mt-1 text-small text-muted-foreground">{frases.capital_pagado_texto}</div>
      {frases.intereses_saldada_texto && <div className="mt-1 text-small text-pasivos">{frases.intereses_saldada_texto}</div>}
    </Item>
  )
}
