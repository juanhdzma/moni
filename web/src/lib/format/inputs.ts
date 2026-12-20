
interface MoneyInputLike {
  value: string
  selectionStart: number | null
  setSelectionRange(start: number, end: number): void
}

export function fmtMoneyInput(el: MoneyInputLike, conSigno = false): void {
  const caret = el.selectionStart ?? el.value.length
  const digitos = el.value.slice(0, caret).replace(/\D/g, '')
  const signo = conSigno && /^\s*[-−]/.test(el.value) ? '-' : ''

  const entera = el.value.replace(/[^\d,]/g, '').split(',')[0] || ''
  const sinCeros = entera.replace(/^0+(?=\d)/, '')
  const digitosAntes = Math.max(0, digitos.length - (entera.length - sinCeros.length))
  el.value = signo + sinCeros.replace(/\B(?=(\d{3})+(?!\d))/g, '.')

  let pos = caret > 0 ? signo.length : 0
  for (let vistos = 0; pos < el.value.length && vistos < digitosAntes; pos++) {
    const c = el.value.charAt(pos)
    if (c >= '0' && c <= '9') vistos++
  }
  el.setSelectionRange(pos, pos)
}

export function parseMoney(value: string): number {
  return parseFloat(value.replace(/\./g, '').replace(',', '.')) || 0
}

export const montoOpcional = (value: string): number | undefined => (/\d/.test(value) ? parseMoney(value) : undefined)


// El texto que no es número viaja tal cual para que el backend lo rechace; null borraría lo guardado.
export function numeroEscrito(value: string): number | null {
  if (!value.trim()) return null
  const n = Number(value)
  return Number.isFinite(n) ? n : (value as unknown as number)
}
