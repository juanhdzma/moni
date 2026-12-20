import { describe, expect, it } from 'vitest'
import { fmtMoneyInput, montoOpcional, numeroEscrito, parseMoney } from '@/lib/format'

function input(value: string, caret: number | null = value.length) {
  return {
    value,
    selectionStart: caret,
    setSelectionRange(a: number) {
      this.selectionStart = a
    },
  }
}

describe('fmtMoneyInput con separadores', () => {
  it.each([
    ['1,2,3', '1'],
    ['1,23,4,5', '1'],
    ['1.234,56', '1.234'],
    ['12345,', '12.345'],
    [',5', ''],
    ['', ''],
    ['abc', ''],
    ['1.2.3.4', '1.234'],
    ['-5', '5'],
    ['1234567890', '1.234.567.890'],
    ['100', '100'],
    ['1000', '1.000'],
    ['05000', '5.000'],
    ['-05', '5'],
    ['00', '0'],
    ['0', '0'],
  ])('%j queda como %j', (entrada, esperado) => {
    const el = input(entrada)
    fmtMoneyInput(el)
    expect(el.value).toBe(esperado)
  })

  it('sin selectionStart el caret termina al final', () => {
    const el = input('1234567', null)
    fmtMoneyInput(el)
    expect(el.value).toBe('1.234.567')
    expect(el.selectionStart).toBe(9)
  })

  it('con varias comas el caret queda dentro del valor ya recortado', () => {
    const el = input('1,2,3')
    fmtMoneyInput(el)
    expect(el.selectionStart).toBe(1)
  })

  it('al quitar el cero inicial el caret sigue detrás del dígito escrito', () => {
    const el = input('05.000', 2)
    fmtMoneyInput(el)
    expect([el.value, el.selectionStart]).toEqual(['5.000', 1])
  })

  it.each([
    { entrada: '000', caret: 3, conSigno: false, queda: ['0', 1] },
    { entrada: '0012345', caret: 3, conSigno: false, queda: ['12.345', 1] },
    { entrada: '0012345', caret: 7, conSigno: false, queda: ['12.345', 6] },
    { entrada: '0005', caret: 1, conSigno: false, queda: ['5', 0] },
    { entrada: '-007', caret: 4, conSigno: true, queda: ['-7', 2] },
    { entrada: '-007', caret: 2, conSigno: true, queda: ['-7', 1] },
  ])('con varios ceros iniciales, $entrada con caret en $caret queda $queda', ({ entrada, caret, conSigno, queda }) => {
    const el = input(entrada, caret)
    fmtMoneyInput(el, conSigno)
    expect([el.value, el.selectionStart]).toEqual(queda)
  })

  it('borrar hasta vacío deja caret en 0', () => {
    const el = input('', 0)
    fmtMoneyInput(el)
    expect(el.selectionStart).toBe(0)
  })
})

describe('parseMoney', () => {
  it.each([
    ['1.234,56', 1234.56],
    ['1,2,3', 1.2],
    ['abc', 0],
    ['-5', -5],
    ['1.000.000', 1_000_000],
    ['0,5', 0.5],
    [',', 0],
    ['   ', 0],
  ])('%j da %d', (entrada, esperado) => {
    expect(parseMoney(entrada)).toBe(esperado)
  })
})

describe('montos con signo', () => {
  const caja = (value: string) => ({ value, selectionStart: value.length, setSelectionRange: () => undefined })

  it('conserva el menos solo donde se permite saldo a favor', () => {
    const conSigno = caja('-5000')
    fmtMoneyInput(conSigno, true)
    expect(conSigno.value).toBe('-5.000')
    const sinSigno = caja('-5000')
    fmtMoneyInput(sinSigno)
    expect(sinSigno.value).toBe('5.000')
  })

  it('montoOpcional omite lo vacío y respeta el cero y el negativo', () => {
    expect(montoOpcional('')).toBeUndefined()
    expect(montoOpcional('-')).toBeUndefined()
    expect(montoOpcional('0')).toBe(0)
    expect(montoOpcional('-5.000')).toBe(-5000)
  })
})

describe('escritura de montos', () => {
  it('el monto se formatea con puntos de miles', () => {
    const el = input('1234567')
    fmtMoneyInput(el)
    expect(el.value).toBe('1.234.567')
  })

  it('el caret se queda donde estaba, no salta al final', () => {
    const el = input('1.2934', 4)
    fmtMoneyInput(el)
    expect(el.value).toBe('12.934')
    expect(el.value.slice(0, el.selectionStart ?? 0)).toBe('12.9')
  })

  it('el caret sobrevive a la aparición de un separador', () => {
    const el = input('1234', 4)
    fmtMoneyInput(el)
    expect(el.value).toBe('1.234')
    expect(el.selectionStart).toBe(5)
  })

  it('caret al principio se queda al principio', () => {
    const el = input('1234', 0)
    fmtMoneyInput(el)
    expect(el.selectionStart).toBe(0)
  })

  it('se ignora todo lo que no sea dígito', () => {
    const el = input('12a3$4')
    fmtMoneyInput(el)
    expect(el.value).toBe('1.234')
    expect(parseMoney(el.value)).toBe(1234)
  })

  it('parseMoney entiende coma decimal y puntos de miles', () => {
    expect(parseMoney('1.234.567')).toBe(1234567)
    expect(parseMoney('1.234,5')).toBe(1234.5)
    expect(parseMoney('')).toBe(0)
  })
})

describe('numeroEscrito', () => {
  it.each([
    ['', null],
    ['  ', null],
    ['15', 15],
    ['0', 0],
    ['15.5', 15.5],
    ['15,5', '15,5'],
    ['abc', 'abc'],
  ])('%j viaja como %j', (escrito, enviado) => {
    expect(numeroEscrito(escrito)).toBe(enviado)
  })
})
