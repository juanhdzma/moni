import { TEXTOS } from '@/lib/textos'
export const soloFecha = (valor: string | null | undefined): string => (valor ?? '').split('T')[0] ?? ''

function mediodia(s: string): Date {
  const m = String(s).trim().slice(0, 10).match(/^(\d{4})-(\d{2})-(\d{2})$/)
  if (!m) return new Date(NaN)
  const month = +(m[2] ?? 0)
  const day = +(m[3] ?? 0)
  if (month < 1 || month > 12 || day < 1 || day > 31) return new Date(NaN)
  return new Date(+(m[1] ?? 0), month - 1, day, 12)
}

const fechaCompleta = (d: Date): string =>
  d.toLocaleDateString('es-CO', { day: '2-digit', month: '2-digit', year: 'numeric' })

export function fmtDate(s: string | null | undefined): string {
  if (!s) return TEXTOS.sin_dato
  const d = mediodia(s)
  return Number.isNaN(d.getTime()) ? s : fechaCompleta(d)
}

export function fmtDateShort(s: string | null | undefined): string {
  if (!s) return TEXTOS.sin_dato
  const d = mediodia(s)
  return Number.isNaN(d.getTime()) ? TEXTOS.sin_dato : d.toLocaleDateString('es-CO', { day: '2-digit', month: 'short' })
}
