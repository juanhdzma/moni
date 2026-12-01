import { fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactElement } from 'react'
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest'
import { ActivoValorForm } from '@/features/activos/forms/ActivoValorForm'
import { ActivoVentaForm } from '@/features/activos/forms/ActivoVentaForm'
import { AporteForm } from '@/features/inversiones/forms/AporteForm'
import { ValorForm } from '@/features/inversiones/forms/ValorForm'
import { AdelantoForm } from '@/features/pasivos/forms/AdelantoForm'
import { PagoForm } from '@/features/pasivos/forms/PagoForm'
import { TasaField } from '@/controls/inputs/TasaField'
import { activo, inversion, pasivo } from '@/test/factories'
import { mockFetch } from '@/test/mockFetch'
import { precargarMeta, renderWithProviders } from '@/test/render'

beforeAll(precargarMeta)
afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

const casos: [string, ReactElement, string, string, string][] = [
  ['pago', <PagoForm d={pasivo({ id: 1 })} modo="abono" />, '/api/pasivo/1/pago/preview', 'm-monto', 'total_pagado'],
  ['adelanto', <AdelantoForm d={pasivo({ id: 1 })} />, '/api/pasivo/1/adelanto/preview', 'm-saldo-nuevo', 'nuevo_saldo'],
  ['venta', <ActivoVentaForm activo={activo({ id: 4 })} />, '/api/activo/4/venta/preview', 'm-precio', 'precio'],
  ['valor de un bien', <ActivoValorForm activo={activo({ id: 4 })} />, '/api/activo/4/valor/preview', 'm-nuevo-valor', 'nuevo_valor'],
  ['valor de una inversión', <ValorForm inv={inversion({ id: 6 })} />, '/api/inv/6/valor/preview', 'm-nuevo-valor', 'nuevo_valor'],
  ['aporte', <AporteForm inv={inversion({ id: 6 })} />, '/api/inv/6/aporte/preview', 'm-monto', 'monto'],
]

describe('el preview se vuelve a pedir al cambiar lo escrito', () => {
  it.each(casos)('%s', async (_, form, url, id, llave) => {
    const f = mockFetch({ [`POST ${url}`]: () => null })
    const user = userEvent.setup()
    renderWithProviders(form)
    const campo = document.getElementById(id) as HTMLInputElement
    const ultimo = () => (f.callsTo('POST', url).at(-1)?.body as Record<string, unknown> | undefined)?.[llave]
    await user.clear(campo)
    await user.type(campo, '111')
    await waitFor(() => expect(ultimo()).toBe(111))
    await user.type(campo, '2')
    await waitFor(() => expect(ultimo()).toBe(1112))
  })

  it('pago: cambiar solo el saldo nuevo también refresca', async () => {
    const url = '/api/pasivo/1/pago/preview'
    const f = mockFetch({ [`POST ${url}`]: () => null })
    const user = userEvent.setup()
    renderWithProviders(<PagoForm d={pasivo({ id: 1 })} modo="abono" />)
    await waitFor(() => expect(f.callsTo('POST', url)).toHaveLength(1))
    await user.type(document.getElementById('m-saldo-nuevo') as HTMLElement, '500')
    await waitFor(() => expect(f.callsTo('POST', url).at(-1)?.body).toMatchObject({ nuevo_saldo: 500 }))
  })

  it('adelanto: cambiar solo el monto también refresca', async () => {
    const url = '/api/pasivo/1/adelanto/preview'
    const f = mockFetch({ [`POST ${url}`]: () => null })
    const user = userEvent.setup()
    renderWithProviders(<AdelantoForm d={pasivo({ id: 1 })} />)
    await user.type(document.getElementById('m-saldo-nuevo') as HTMLElement, '900')
    await waitFor(() => expect(f.callsTo('POST', url).at(-1)?.body).toMatchObject({ nuevo_saldo: 900 }))
    await user.type(document.getElementById('m-monto') as HTMLElement, '500')
    await waitFor(() => expect(f.callsTo('POST', url).at(-1)?.body).toMatchObject({ monto: 500, nuevo_saldo: 900 }))
  })

  it('adelanto: sin preview no hay desglose y una comisión en cero no se muestra', async () => {
    const url = '/api/pasivo/1/adelanto/preview'
    mockFetch({ [`POST ${url}`]: { comision: 0, nuevo_saldo: 900 } })
    const user = userEvent.setup()
    renderWithProviders(<AdelantoForm d={pasivo({ id: 1 })} />)
    expect(document.getElementById('adelanto-breakdown')).not.toHaveClass('visible')
    await user.type(document.getElementById('m-saldo-nuevo') as HTMLElement, '900')
    await waitFor(() => expect(document.getElementById('adelanto-breakdown')).toHaveClass('visible'))
    expect(document.getElementById('adelanto-comision')).toBeNull()
  })

  it('adelanto: sin saldo escrito no pide preview', async () => {
    vi.useFakeTimers()
    const f = mockFetch()
    renderWithProviders(<AdelantoForm d={pasivo({ id: 1 })} />)
    fireEvent.change(document.getElementById('m-monto') as HTMLElement, { target: { value: '500' } })
    await vi.advanceTimersByTimeAsync(1000)
    expect(f.callsTo('POST', '/api/pasivo/1/adelanto/preview')).toHaveLength(0)
  })

  it('la equivalencia de tasa no se pide en 0 y sí al escribir una tasa', async () => {
    vi.useFakeTimers()
    const f = mockFetch()
    const { rerender } = renderWithProviders(<TasaField label="Tasa" value="0" onChange={() => undefined} tipo="ea" onTipo={() => undefined} />)
    await vi.advanceTimersByTimeAsync(1000)
    expect(f.calls.filter((c) => c.url.startsWith('/api/calc/tasa'))).toHaveLength(0)
    rerender(<TasaField label="Tasa" value="12" onChange={() => undefined} tipo="ea" onTipo={() => undefined} />)
    await vi.advanceTimersByTimeAsync(1000)
    expect(f.calls.filter((c) => c.url.startsWith('/api/calc/tasa'))).toHaveLength(1)
  })
})

describe('fecha de valoración de un bien', () => {
  it('se manda cuando la persona la elige', async () => {
    const f = mockFetch({ 'POST /api/activo/4/valor': {} })
    renderWithProviders(<ActivoValorForm activo={activo({ id: 4 })} />)
    fireEvent.change(document.querySelector('.cdp-native') as HTMLElement, { target: { value: '2026-08-03' } })
    await userEvent.click(screen.getByRole('button', { name: 'Actualizar' }))
    await waitFor(() => expect(f.callsTo('POST', '/api/activo/4/valor')).toHaveLength(1))
    expect(f.callsTo('POST', '/api/activo/4/valor')[0]?.body).toMatchObject({ fecha: '2026-08-03' })
  })
})
