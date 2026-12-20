import type { ReactNode } from 'react'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { useMoneda } from '@/shell/hooks/datos/useMoneda'
import { cn } from '@/lib/utils'
import type { Frase, Segmento, TextoVacio, Tono } from '@/types'
import { Skeleton } from '@/components/Skeleton'
import { claseDeTono } from '@/components/tono'
import { EmptyCard } from '@/components/EmptyCard'
import { ErrorTexto } from '@/controls/forms/FormStatus'
import { TEXTOS } from '@/lib/textos'

const ANCHO_MIN_SEGMENTO = 4

export const CLASE_TARJETA = 'rounded-2xl border bg-card p-5 text-card-foreground sm:p-6'

export function FraseTexto({ frase }: { frase: Frase }) {
  return (
    <>
      {frase.partes.map((p, i) => (p.tono ? <span key={i} className={cn('font-semibold', p.tono === 'fuerte' ? 'text-foreground' : claseDeTono(p.tono).texto)}>{p.texto}</span> : p.texto))}
    </>
  )
}

export function Panel({
  id,
  titulo,
  frase,
  extra,
  className,
  error,
  children,
}: {
  id: string
  titulo: string
  frase?: ReactNode
  extra?: ReactNode
  className?: string
  error?: string | null
  children: ReactNode
}) {
  return (
    <section id={id} aria-labelledby={`${id}-titulo`} className={cn(CLASE_TARJETA, className)}>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
        <h2 id={`${id}-titulo`} className="text-sm font-semibold text-muted-foreground">
          {titulo}
        </h2>
        {extra}
      </div>
      {error ? (
        <ErrorTexto className="py-4">{error}</ErrorTexto>
      ) : (
        <>
          {frase && <div className="mb-4 text-body leading-snug text-foreground">{frase}</div>}
          {children}
        </>
      )}
    </section>
  )
}

export function Periodos<T extends string>({
  id,
  label,
  options,
  value,
  onChange,
}: {
  id: string
  label: string
  options: readonly { value: T; label: string }[]
  value: NoInfer<T> | ''
  onChange: (p: T) => void
}) {
  return (
    <ToggleGroup
      id={id}
      type="single"
      size="sm"
      aria-label={label}
      value={value}
      onValueChange={(v) => {
        const elegida = options.find((o) => o.value === v)
        if (elegida) onChange(elegida.value)
      }}
    >
      {options.map((o) => (
        <ToggleGroupItem key={o.value} value={o.value} className="max-sm:min-h-11">
          {o.label}
        </ToggleGroupItem>
      ))}
    </ToggleGroup>
  )
}

export function Barra({ pct, className }: { pct: number; className?: string }) {
  return (
    <span aria-hidden="true" className="block h-2 w-full overflow-hidden rounded-full bg-muted">
      <span className={cn('block h-full rounded-full', className)} style={{ width: `${pct}%` }} />
    </span>
  )
}

export function Total({ label, valor, className }: { label: ReactNode; valor: ReactNode; className?: string }) {
  return (
    <div className={cn('mt-3 flex items-baseline justify-between border-t-2 border-foreground/80 pt-2 text-body font-semibold', className)}>
      <span>{label}</span>
      <span>{valor}</span>
    </div>
  )
}

const esFrase = (dato: unknown): dato is Frase => typeof dato === 'object' && dato !== null && 'partes' in dato

const claseDeSegmento = (s: { tono?: Tono }, color?: string) => (s.tono ? claseDeTono(s.tono).fondo : color)

export function Resumen({
  id,
  titulo,
  valor,
  valorClassName,
  dato,
  segmentos,
  color,
  extra,
  loaded,
  error,
  vacio,
  textoCero,
}: {
  id: string
  titulo: string
  valor: ReactNode
  valorClassName?: string
  dato?: ReactNode | Frase
  segmentos: (Segmento & { tono?: Tono })[]
  color?: string
  extra?: ReactNode
  loaded: boolean
  error?: string | null
  vacio?: TextoVacio | null
  textoCero?: string | null
}) {
  const { cop } = useMoneda()
  return (
    <section id={id} aria-labelledby={`${id}-titulo`} className={CLASE_TARJETA}>
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <h2 id={`${id}-titulo`} className="text-sm font-medium text-muted-foreground">
            {titulo}
          </h2>
          {error ? (
            <ErrorTexto className="mt-2">{error}</ErrorTexto>
          ) : loaded && vacio ? null : loaded ? (
            <div className="mt-1 flex flex-wrap items-baseline gap-x-3 gap-y-1">
              <span className={cn('text-3xl font-semibold tracking-tight sm:text-4xl', !textoCero && valorClassName)}>{textoCero ?? valor}</span>
              {dato && <span className="text-sm font-medium">{esFrase(dato) ? <span className="text-muted-foreground"><FraseTexto frase={dato} /></span> : dato}</span>}
            </div>
          ) : (
            <Skeleton className="mt-2 h-9 w-48" />
          )}
        </div>
        {extra}
      </div>
      {loaded && vacio && <EmptyCard titulo={vacio.titulo} texto={vacio.texto} />}
      {loaded && segmentos.length > 0 && (
        <>
          <div aria-hidden="true" className="mt-5 flex h-3 gap-1 overflow-hidden rounded-full">
            {segmentos.map((s) => (
              <span key={s.key} className={claseDeSegmento(s, color)} style={{ flexGrow: s.valor, flexBasis: 0, minWidth: ANCHO_MIN_SEGMENTO, opacity: s.opacidad }} />
            ))}
          </div>
          <ul aria-label={TEXTOS.comun.de_que_esta_hecho} className="mt-2.5 flex flex-wrap gap-x-6 gap-y-1 text-sm">
            {segmentos.map((s) => (
              <li key={s.key} className="flex min-w-0 items-center gap-2">
                <span aria-hidden="true" className={cn('size-2.5 shrink-0 rounded-full', claseDeSegmento(s, color))} style={{ opacity: s.opacidad }} />
                <span className="max-w-etiqueta truncate">{s.label}</span>
                <span className="text-muted-foreground">{cop(s.valor)}</span>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  )
}
