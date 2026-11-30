import { within } from '@testing-library/react'
import { afterEach, beforeEach, vi } from 'vitest'
import { pasivo, estado, frasesConNombre } from '@/test/factories'
import { mockFetch } from '@/test/mockFetch'

export const credito = pasivo({
  id: 1,
  nombre: 'Crédito carro',
  monto_inicial: 10000000,
  saldo_actual: 6000000,
  tasa_ea: 20,
  cuota_mensual: 500000,
  proxima_cuota: '2026-09-05',
  dia_cuota: 5,
  pago: {
    cuota: { monto: 500000, nuevo_saldo: null, hint: 'Pre-llenado con la cuota mensual — ajusta si aplica.' },
    abono: { monto: null, nuevo_saldo: null, hint: 'Ingresa cuánto abonaste.' },
    liquidar: { monto: 6000000, nuevo_saldo: 0, hint: 'Ajusta si el banco cobra intereses adicionales al cancelar.' },
  },
  progreso_pct: 40,
  tono_progreso: 'alerta',
  frases: {
    saldo_texto: '$6.000.000',
    saldo_nota: null,
    saldo_tono: 'pasivos',
    detalle: '20,0% EA · $500.000/mes',
    meses_restantes_texto: '~12m',
    progreso_texto: '40,0% pagado',
    intereses_texto: '$800.000',
    intereses_ayuda: 'Suma de los pagos registrados en Moni',
    intereses_saldada_texto: '$800.000 en intereses',
    disponible_texto: null,
    saldada_badge: 'Saldada',
    capital_pagado_texto: 'capital pagado en total',
    columnas: [
      { etiqueta: 'Capital', texto: '$4.000.000', ayuda: null, tono: null },
      { etiqueta: 'Intereses', texto: '$800.000', ayuda: 'Suma de los pagos registrados en Moni', tono: 'pasivos' },
      { etiqueta: 'Total', texto: '$10.000.000', ayuda: null, tono: null },
    ],
    ...frasesConNombre('Crédito carro'),
  },
})
export const tarjeta = pasivo({
  id: 2,
  nombre: 'Visa Oro',
  clase_pasivo: 'tarjeta',
  cupo: 5000000,
  saldo_actual: 1000000,
  franquicia: 'Visa',
  icono_url: '/assets/franquicias/visa.svg',
  modos_disponibles: ['abono', 'liquidar'],
  tiene_cupo: true,
  uso_pct: 20,
  tono_uso: 'positivo',
  frases: {
    saldo_texto: '$1.000.000',
    saldo_nota: null,
    saldo_tono: 'pasivos',
    detalle: 'Cupo $5.000.000',
    meses_restantes_texto: null,
    progreso_texto: '0,0% pagado',
    intereses_texto: '$12.000',
    intereses_ayuda: 'Suma de los pagos registrados en Moni',
    intereses_saldada_texto: null,
    disponible_texto: '$4.000.000',
    saldada_badge: 'Saldada',
    capital_pagado_texto: 'capital pagado en total',
    columnas: [],
    ...frasesConNombre('Visa Oro'),
  },
})
export const saldado = pasivo({
  id: 3,
  nombre: 'Moto',
  monto_inicial: 3000000,
  saldo_actual: 0,
  tasa_ea: 18,
  cuota_mensual: 200000,
  progreso_pct: 100,
  tono_progreso: 'positivo',
  frases: {
    saldo_texto: '$0',
    saldo_nota: null,
    saldo_tono: 'pasivos',
    detalle: '18,0% EA',
    meses_restantes_texto: null,
    progreso_texto: '100,0% pagado',
    intereses_texto: '$150.000',
    intereses_ayuda: 'Suma de los pagos registrados en Moni',
    intereses_saldada_texto: '$150.000 en intereses',
    disponible_texto: null,
    saldada_badge: 'Saldada',
    capital_pagado_texto: 'capital pagado en total',
    columnas: [],
    ...frasesConNombre('Moto'),
  },
})

export const full = () => estado({ pasivos: [credito, tarjeta, saldado] })

export const resumenCompleto = {
  total: 7000000,
  dato: {
    partes: [
      { texto: '$500.000', tono: 'fuerte' },
      { texto: '/mes en cuotas', tono: null },
      { texto: ' · ', tono: null },
      { texto: '$962.000', tono: 'negativo' },
      { texto: ' pagados en intereses', tono: null },
    ],
  },
  segmentos: [
    { key: '1', label: 'Crédito carro', valor: 6000000 },
    { key: '2', label: 'Visa Oro', valor: 1000000 },
  ],
  creditos: [credito],
  tarjetas: [tarjeta],
  terminadas: [saldado],
  texto_vacio: null,
  texto_cero: null,
}

export const conResumen = (r: unknown = resumenCompleto, extra: Record<string, unknown> = {}) =>
  mockFetch({ 'GET /api/pasivos/resumen': r, ...extra })

beforeEach(() => vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 8, 5, 10, 30) }))
afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

export const installFakeDate = () => {
  beforeEach(() => vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 8, 5, 10, 30) }))
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.useRealTimers()
  })
}

export const dialog = () => document.getElementById('modal-overlay') as HTMLElement
export const hdr = { 'X-Moni-Request': '1', 'Content-Type': 'application/json' }
export const acc = (f: ReturnType<typeof mockFetch>) => f.mutations().filter((c) => !c.url.endsWith('/preview'))
export const filaDe = (grid: string, name: string) => within(document.getElementById(grid) as HTMLElement).findByText(name)
