import { TEXTOS } from '@/lib/textos'
import type { ReactNode } from 'react'
import { Variacion } from '@/components/Monto'
import type { PreviewValor } from '@/types'

export function Breakdown({ id, visible, children }: { id: string; visible: boolean; children: ReactNode }) {
  return (
    <div id={id} role="status" aria-live="polite">
      {visible ? <div className="breakdown">{children}</div> : <span className="sr-only">{TEXTOS.calculando}</span>}
    </div>
  )
}

export function BreakdownRow({ id, label, children }: { id: string; label: string; children: ReactNode }) {
  return (
    <div className="breakdown-row">
      <span className="breakdown-label">{label}</span>
      <span className="breakdown-value" id={id}>
        {children}
      </span>
    </div>
  )
}

interface VariacionProps {
  id: string
  idDelta: string
  idTotal: string
  labelTotal: string
  visible: boolean
  preview: PreviewValor | null
}

export function BreakdownVariacion({ id, idDelta, idTotal, labelTotal, visible, preview }: VariacionProps) {
  return (
    <Breakdown id={id} visible={visible}>
      <BreakdownRow id={idDelta} label={TEXTOS.dashboard.cambio_desde_ultimo}>
        {preview ? <Variacion valor={preview.delta} tono={preview.delta_tono} signo={preview.delta_signo} /> : '—'}
      </BreakdownRow>
      <BreakdownRow id={idTotal} label={labelTotal}>
        {preview ? <Variacion valor={preview.total} tono={preview.total_tono} signo={preview.total_signo} porcentaje={preview.total_pct} /> : '—'}
      </BreakdownRow>
    </Breakdown>
  )
}
