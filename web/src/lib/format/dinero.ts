export const entero = (n: number | null | undefined): string =>
  new Intl.NumberFormat('es-CO', { maximumFractionDigits: 0 }).format(n || 0)

export function formatearCop(n: number | null | undefined, simbolo: string): string {
  const cifra = entero(Math.abs(n || 0))
  return ((n || 0) < 0 && cifra !== '0' ? '−' : '') + simbolo + cifra
}

export function pct(n: number | null | undefined, d = 1): string {
  return new Intl.NumberFormat('es-CO', { minimumFractionDigits: d, maximumFractionDigits: d }).format(n || 0)
}
