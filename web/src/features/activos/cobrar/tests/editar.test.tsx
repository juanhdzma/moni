import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { PorCobrar } from '@/features/activos/cobrar'
import { estado } from '@/test/factories'
import { mockFetch } from '@/test/mockFetch'
import { casillaRegistro } from '@/test/ui'
import { renderWithProviders } from '@/test/render'
import type { PorCobrar as Fila } from '@/types'

afterEach(() => vi.unstubAllGlobals())

const fila = (extra: Partial<Fila> = {}): Fila => ({
  id: 3, nombre: 'Amigo', monto_prestado: 1000, saldo_actual: 600, fecha: '2026-06-01', fecha_cobro: '2026-07-01', fecha_formulario: '2026-06-01', fecha_cobro_formulario: '2026-07-01', notas: 'ojo',
  textos: { detalle: 'Prestado $1.000', cobrado: '', progreso: '', fecha_cobro: null, titulo_cobro: '', titulo_prestar: '', confirmar_eliminar: '¿Eliminar "Amigo"?' },
  ...extra,
})
const saldada = fila({ id: 9, nombre: 'Ana', saldo_actual: 0 })

async function setup(items: Fila[] = [fila()], terminados: Fila[] = []) {
  const f = mockFetch({
    'GET /api/por-cobrar/resumen': { total_actual: 600, items, terminados, titulo_terminados: terminados.length ? 'Ya pagaron: 1' : null },
    'GET /api/cobrar/3': fila(),
    'GET /api/cobrar/9': saldada,
    'PUT /api/cobrar/3': {},
    'DELETE /api/cobrar/3': null,
  })
  renderWithProviders(<PorCobrar />, { estado: estado({ hoy: '2026-06-15' }) })
  await screen.findByText(items[0]?.nombre ?? 'Ya pagaron: 1')
  return { f, user: userEvent.setup() }
}

const abrirEdicion = async (user: ReturnType<typeof userEvent.setup>) => {
  await user.click(screen.getByRole('button', { name: 'Más acciones' }))
  await user.click(screen.getByRole('button', { name: 'Editar' }))
  await screen.findByRole('button', { name: 'Guardar cambios' })
}

const campo = (id: string) => document.getElementById(id) as HTMLInputElement
const escribir = async (user: ReturnType<typeof userEvent.setup>, id: string, texto: string) => {
  await user.clear(campo(id))
  if (texto) await user.type(campo(id), texto)
}

describe('editar un préstamo por cobrar', () => {
  it('precarga la fila y manda el PUT completo, recortado y sin crear_tx', async () => {
    const { f, user } = await setup()
    await abrirEdicion(user)
    expect(document.getElementById('modal-overlay')).toHaveTextContent('Editar préstamo')
    expect(campo('m-saldo')).toHaveValue('600')
    expect(casillaRegistro()).toBeNull()
    await escribir(user, 'm-nombre', '  Amiga  ')
    await escribir(user, 'm-notas', '  nota  ')
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'PUT', url: '/api/cobrar/3', headers: { 'X-Moni-Request': '1' } })
    expect(f.mutations()[0]?.body).toEqual({
      nombre: 'Amiga', monto_prestado: 1000, saldo_actual: 600, fecha: '2026-06-01', fecha_cobro: '2026-07-01', notas: 'nota',
    })
  })

  it.each([
    ['0', 0],
    ['', undefined],
  ])('saldo "%s": perdona con 0 y omite el campo vacío', async (texto, esperado) => {
    const { f, user } = await setup()
    await abrirEdicion(user)
    await escribir(user, 'm-saldo', texto)
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect((f.mutations()[0]?.body as Record<string, unknown>).saldo_actual).toBe(esperado)
  })

  it('borra con confirmación', async () => {
    const { f, user } = await setup()
    await abrirEdicion(user)
    await user.click(screen.getByRole('button', { name: 'Eliminar' }))
    expect(screen.getByRole('dialog')).toHaveTextContent('¿Eliminar "Amigo"?')
    expect(f.mutations()).toHaveLength(0)
    await user.click(screen.getByRole('button', { name: 'Eliminar' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'DELETE', url: '/api/cobrar/3' })
  })

  it('los saldados aparecen aparte y se pueden editar', async () => {
    const { user } = await setup([], [saldada])
    const resumen = screen.getByText('Ya pagaron: 1').closest('details') as HTMLElement
    expect(resumen).toHaveTextContent('Ana · Prestado $1.000')
    await user.click(within(resumen).getByRole('button', { name: 'Editar', hidden: true }))
    await waitFor(() => expect(campo('m-nombre')).toHaveValue('Ana'))
  })

  it('sin saldados no pinta el desplegable', async () => {
    await setup()
    expect(document.querySelector('details')).toBeNull()
  })
})
