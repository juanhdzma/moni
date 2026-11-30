import { formatearCop, formatearCopCorto } from '@/lib/format'

const SIMBOLO = '$'

const MONEDA = {
  simbolo: SIMBOLO,
  cop: (n: number | null | undefined) => formatearCop(n, SIMBOLO),
  copShort: (n: number) => formatearCopCorto(n, SIMBOLO),
}

export function useMoneda() {
  return MONEDA
}
