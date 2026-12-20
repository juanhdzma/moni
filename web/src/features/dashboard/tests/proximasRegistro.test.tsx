import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { ProximasOperaciones } from '@/features/dashboard/components/ProximasOperaciones'
import { inversion, pasivo, recurrente } from '@/test/factories'
import { mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import type { OperacionProxima, PorCobrar } from '@/types'
import { PROXIMAS } from './fixtures'

afterEach(() => vi.unstubAllGlobals())

const cobro: PorCobrar = {
  id: 4, nombre: 'Amigo', monto_prestado: 1000, saldo_actual: 600, fecha: '2026-06-01', fecha_cobro: '2026-08-21', fecha_formulario: '2026-06-01', fecha_cobro_formulario: '2026-08-21', notas: '',
  textos: { detalle: '', cobrado: '', progreso: '', fecha_cobro: null, titulo_cobro: 'Registrar cobro · Amigo', titulo_prestar: '', confirmar_eliminar: '' },
}
const op = (tipo: OperacionProxima['tipo'], fuente_id: number, etiqueta: string): OperacionProxima => ({
  ...(PROXIMAS.items[0] as OperacionProxima), tipo, fuente_id, etiqueta, clave: `${tipo}:${fuente_id}:2026-08-20`, aria_registrar: `Registrar: ${etiqueta}`,
})

describe('registrar desde Próximas operaciones, con los formularios reales', () => {
  it.each([
    ['pasivo', 1, 'GET /api/pasivo/1', pasivo({ id: 1 }), '/api/pasivo/1/pago', { modo: 'cuota' }],
    ['inversion', 2, 'GET /api/inv/2', inversion({ id: 2 }), '/api/inv/2/rendimiento', {}],
    ['recurrente', 3, 'GET /api/rec/3', recurrente({ id: 3 }), '/api/tx', {}],
    ['cobro', 4, 'GET /api/cobrar/4', cobro, '/api/cobrar/4/cobro', {}],
  ] as const)('%s: abre su formulario y al guardar manda op_clave', async (tipo, id, rutaFila, fila, url, extra) => {
    const f = mockFetch({
      'GET /api/proximas-operaciones': { ...PROXIMAS, items: [op(tipo, id, 'Fila')] },
      [rutaFila]: fila,
      [`POST ${url}`]: {},
    })
    const user = userEvent.setup()
    renderWithProviders(<ProximasOperaciones />)
    await user.click(await screen.findByRole('button', { name: 'Registrar: Fila' }))
    const guardar = await waitFor(() => {
      const boton = document.querySelector<HTMLElement>('#modal-overlay button[type="submit"]')
      expect(boton).not.toBeNull()
      return boton as HTMLElement
    })
    await user.click(guardar)
    await waitFor(() => expect(f.callsTo('POST', url)).toHaveLength(1))
    expect(f.callsTo('POST', url)[0]?.body).toMatchObject({ ...extra, op_clave: `${tipo}:${id}:2026-08-20` })
  })
})
