import { describe, expect, it } from 'vitest'
import { entero, formatearCop, pct } from '@/lib/format'

describe('entero', () => {
  it.each([
    [1234.56, '1.235'],
    [1234.4, '1.234'],
    [0.4, '0'],
    [0.5, '1'],
    [-1234.5, '-1.235'],
    [999.5, '1.000'],
    [0, '0'],
    [undefined, '0'],
    [NaN, '0'],
  ])('%s se pinta como %s', (n, esperado) => {
    expect(entero(n)).toBe(esperado)
  })
})

describe('formatearCop', () => {
  it('antepone el símbolo, redondea y tolera null', () => {
    expect(formatearCop(1234.56, '$')).toBe('$1.235')
    expect(formatearCop(null, 'US$')).toBe('US$0')
    expect(formatearCop(undefined, '')).toBe('0')
  })

  it.each([
    [-1000, '−$1.000'],
    [-1_234_567_890, '−$1.234.567.890'],
    [-0.4, '$0'],
  ])('el negativo %d se escribe %s', (n, esperado) => {
    expect(formatearCop(n, '$')).toBe(esperado)
  })
})

describe('pct', () => {
  it.each([
    [1234.5, undefined, '1.234,5'],
    [5, 0, '5'],
    [0.05, 1, '0,1'],
    [0.04, 1, '0,0'],
    [-3.456, 2, '-3,46'],
    [undefined, 2, '0,00'],
    [0, undefined, '0,0'],
  ])('pct(%s, %s) = %s', (n, d, esperado) => {
    expect(pct(n, d)).toBe(esperado)
  })
})

describe('formatos básicos', () => {
  it('entero usa puntos de miles', () => {
    expect(entero(1234567)).toBe('1.234.567')
    expect(entero(null)).toBe('0')
  })

  it('pct respeta los decimales', () => {
    expect(pct(12.345)).toBe('12,3')
    expect(pct(12.345, 2)).toBe('12,35')
    expect(pct(null)).toBe('0,0')
  })
})
