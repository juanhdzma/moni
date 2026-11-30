import { formatearCop } from '@/lib/format'
import { useMeta } from './useMeta'

export function useMoneda() {
  const simbolo = useMeta()?.moneda.simbolo ?? ''
  return { simbolo, cop: (n: number | null | undefined) => formatearCop(n, simbolo) }
}
