import { describe, expect, it } from 'vitest'
import { fmtDate, fmtDateShort, soloFecha } from '@/lib/format'

describe('fmtDate: entradas', () => {
  it('recorta espacios alrededor', () => {
    expect(fmtDate('  2026-08-15  ')).toBe('15/08/2026')
  })

  it('una fecha vieja con hora muestra solo el día', () => {
    expect(fmtDate('2026-08-15T10:30')).toBe('15/08/2026')
    expect(fmtDate('2026-08-15 10:30:45')).toBe('15/08/2026')
  })

  it.each(['x2026-08-15', '2026-8-15', '26-08-15', '2026-08-1', 'x2026-08-15T10:30', '12026-08-15'])(
    '%s no es una fecha reconocida y se devuelve tal cual',
    (s) => {
      expect(fmtDate(s)).toBe(s)
      expect(fmtDateShort(s)).toBe('—')
    },
  )

  it.each([null, undefined, ''])('el valor vacío %j da raya en las dos variantes', (v) => {
    expect(fmtDate(v)).toBe('—')
    expect(fmtDateShort(v)).toBe('—')
  })

  it('un valor de solo espacios se devuelve tal cual en vez de formatearse', () => {
    expect(fmtDate('   ')).toBe('   ')
    expect(fmtDateShort('   ')).toBe('—')
  })
})

describe('bordes de mes y día (mediodia)', () => {
  it.each([
    ['2026-01-01', '01/01/2026'],
    ['2026-12-31', '31/12/2026'],
    ['2026-12-01', '01/12/2026'],
    ['2026-01-31', '31/01/2026'],
  ])('%s es válida', (s, esperado) => {
    expect(fmtDate(s)).toBe(esperado)
  })

  it.each(['2026-00-10', '2026-13-10', '2026-12-32', '2026-01-00', '2026-99-99'])('%s está fuera de rango: fmtDate devuelve la entrada y la corta da raya', (s) => {
    expect(fmtDate(s)).toBe(s)
    expect(fmtDateShort(s)).toBe('—')
  })

  it('fmtDateShort muestra día y mes abreviado, sin año', () => {
    expect(fmtDateShort('2026-12-31')).toMatch(/^31 (de )?dic\.?$/)
    expect(fmtDateShort('2026-01-01')).toMatch(/^0?1 (de )?ene\.?$/)
  })

  it('el mediodía local evita correr el día en GMT-5', () => {
    expect(fmtDate('2026-03-01')).toBe('01/03/2026')
    expect(fmtDate('2026-03-01T00:00')).toBe('01/03/2026')
    expect(fmtDate('2026-03-01T23:59')).toBe('01/03/2026')
  })
})

describe('soloFecha', () => {
  it('toma lo anterior a la primera T y deja pasar otras cosas', () => {
    expect(soloFecha('2026-08-15T10:30T11')).toBe('2026-08-15')
    expect(soloFecha('')).toBe('')
    expect(soloFecha('T10:30')).toBe('')
    expect(soloFecha('2026-08-15 10:30')).toBe('2026-08-15 10:30')
  })
})

describe('fechas sueltas', () => {
  it('las fechas sueltas se normalizan al formatearlas', () => {
    expect(fmtDate('2026-08-15')).toBe('15/08/2026')
  })

  it('soloFecha corta la hora y tolera vacíos', () => {
    expect(soloFecha('2026-08-15T10:30')).toBe('2026-08-15')
    expect(soloFecha('2026-08-15')).toBe('2026-08-15')
    expect(soloFecha(null)).toBe('')
    expect(soloFecha(undefined)).toBe('')
  })

  it('fechas: dd/mm/aaaa sin correrse un día', () => {
    expect(fmtDate('2026-08-01')).toBe('01/08/2026')
    expect(fmtDate('')).toBe('—')
    expect(fmtDateShort('2026-08-01')).toMatch(/^0?1 (de )?ago/)
  })

  it('una fecha inexistente desborda como el parseo viejo (2026-02-31 es 03/03) y fuera de rango se rechaza', () => {
    expect(fmtDate('2026-02-31')).toBe('03/03/2026')
    expect(fmtDateShort('2026-13-01')).toBe('—')
    expect(fmtDateShort('2026-01-32')).toBe('—')
    expect(fmtDateShort('2026-01-00')).toBe('—')
    expect(fmtDateShort('basura')).toBe('—')
  })
})
