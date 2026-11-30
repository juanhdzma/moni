import { useMeta } from './useMeta'

export function useEtiquetaMoneda(): (label: string) => string {
  const codigo = useMeta()?.moneda.codigo ?? ''
  return (label) => `${label} (${codigo})`
}
