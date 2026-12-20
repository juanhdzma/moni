import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { conAfectadas, failure, mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { useData } from '@/shell/providers/DataProvider'
import { useModal } from '@/shell/providers/ModalProvider'
import { useMutations } from '@/shell/hooks/acciones/useMutations'
import { pasivo } from '@/test/factories'
import { pagarPasivo, pausarRecurrente, registrarRendimiento } from '@/lib/api'
import type { PasivoPago } from '@/types'

const PAGO: PasivoPago = { modo: 'cuota', total_pagado: 5, notas: '', registrar_tx: true }

function Harness() {
  const { crudOp, crudOpOrBanner, accion, accionOrBanner } = useMutations()
  const { banner, versiones } = useData()
  const err = (e: unknown) => document.body.setAttribute('data-err', e instanceof Error ? e.message : '')
  return (
    <>
      <div data-testid="banner">{banner}</div>
      <output data-testid="pasivos">{versiones.pasivos ?? 0}</output>
      <output data-testid="transacciones">{versiones.transacciones ?? 0}</output>
      <button onClick={() => void crudOp('pasivo', 'update', { ...pasivo({ id: 7, nombre: 'X' }), clase_pasivo: 'prestamo', crear_tx: false } as never)}>upd</button>
      <button onClick={() => void accion((o) => pagarPasivo(3, PAGO, o)).catch(err)}>act</button>
      <button onClick={() => void accionOrBanner((o) => pausarRecurrente(2, false, o))}>actb</button>
      <button onClick={() => void crudOp('tx', 'delete', { id: 9 })}>del</button>
      <button onClick={() => void crudOpOrBanner('rec', 'delete', { id: 2 })}>delb</button>
      <button
        onClick={() =>
          void crudOp('tx', 'add', { fecha: '2026-08-01', tipo: 'gasto', categoria: 'c', descripcion: '', monto: 1, notas: '', tarjeta_id: null }).catch(err)
        }
      >
        add
      </button>
    </>
  )
}

afterEach(() => vi.unstubAllGlobals())

describe('mutaciones', () => {
  it('add: POST /api/tx con header, JSON y recarga solo de transacciones si no hay tarjeta', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/tx': () => conAfectadas({}, 'transacciones') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('add'))
    await waitFor(() => expect(screen.getByTestId('transacciones')).toHaveTextContent('1'))
    expect(screen.getByTestId('pasivos')).toHaveTextContent('0')
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
    const [post] = f.mutations()
    expect(post?.method).toBe('POST')
    expect(post?.url).toBe('/api/tx')
    expect(post?.headers).toEqual({ 'X-Moni-Request': '1', 'Content-Type': 'application/json' })
    expect(post?.body).toEqual({ fecha: '2026-08-01', tipo: 'gasto', categoria: 'c', descripcion: '', monto: 1, notas: '', tarjeta_id: null })
  })

  it('update: PUT /api/pasivo/{id} sin id en el body', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'PUT /api/pasivo/7': () => conAfectadas({}, 'pasivos') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('upd'))
    await waitFor(() => expect(screen.getByTestId('pasivos')).toHaveTextContent('1'))
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
    const [put] = f.mutations()
    expect(put?.method).toBe('PUT')
    expect(put?.url).toBe('/api/pasivo/7')
    expect(put?.body).not.toHaveProperty('id')
    expect(put?.body).toHaveProperty('nombre', 'X')
  })

  it('delete: DELETE sin body ni Content-Type, y recarga', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'DELETE /api/tx/9': () => conAfectadas({}, 'transacciones,pasivos') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('del'))
    await waitFor(() => expect(screen.getByTestId('pasivos')).toHaveTextContent('1'))
    expect(screen.getByTestId('transacciones')).toHaveTextContent('1')
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
    const [del] = f.mutations()
    expect(del?.headers).toEqual({ 'X-Moni-Request': '1' })
    expect(del?.body).toBeUndefined()
  })

  it('accion: POST a la función de lib/api con su payload', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo/3/pago': () => conAfectadas({}, 'pasivos,transacciones') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('act'))
    await waitFor(() => expect(screen.getByTestId('pasivos')).toHaveTextContent('1'))
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
    expect(f.mutations()[0]?.body).toEqual(PAGO)
  })

  it('usa las entidades del header X-Moni-Afectadas, no el payload', async () => {
    const user = userEvent.setup()
    mockFetch({ 'POST /api/tx': conAfectadas({}, 'transacciones,pasivos') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('add'))
    await waitFor(() => expect(screen.getByTestId('pasivos')).toHaveTextContent('1'))
    expect(screen.getByTestId('transacciones')).toHaveTextContent('1')
  })

  it('sin header invalida todo, incluido el bootstrap', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo/3/pago': new Response('{}', { status: 200, headers: { 'Content-Type': 'application/json' } }) })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('act'))
    await waitFor(() => expect(screen.getByTestId('transacciones')).toHaveTextContent('1'))
    expect(screen.getByTestId('pasivos')).toHaveTextContent('1')
    await waitFor(() => expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1))
  })

  it('crudOp propaga el error y no recarga', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo/3/pago': failure(422, [{ msg: 'a' }, { msg: 'b' }]) })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('act'))
    await waitFor(() => expect(document.body.getAttribute('data-err')).toBe('a, b'))
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
  })

  it('crudOpOrBanner: el error de la mutación queda en el banner aunque el refetch también falle', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'DELETE /api/rec/2': failure(500, 'boom'), 'GET /api/bootstrap': failure(503, 'caído') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('delb'))
    await waitFor(() => expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1))
    await waitFor(() => expect(screen.getByTestId('banner')).toHaveTextContent('boom'))
  })

  it('crudOpOrBanner: un refetch exitoso no borra el error de la mutación', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'DELETE /api/rec/2': failure(500, 'boom') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('delb'))
    await waitFor(() => expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1))
    expect(f.mutations()).toHaveLength(1)
    await waitFor(() => expect(screen.getByTestId('banner')).toHaveTextContent('boom'))
  })

  it('accionOrBanner: el POST de acción fallido recarga y deja el error en el banner', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/rec/2/pausar': failure(500, 'boom') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('actb'))
    await waitFor(() => expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'POST', url: '/api/rec/2/pausar', headers: { 'X-Moni-Request': '1' } })
    await waitFor(() => expect(screen.getByTestId('banner')).toHaveTextContent('boom'))
  })

  it('un header presente pero vacío no recarga nada', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/rec/2/pausar': conAfectadas({}, '') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('actb'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(screen.getByTestId('pasivos')).toHaveTextContent('0')
    expect(screen.getByTestId('transacciones')).toHaveTextContent('0')
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
  })

  it('un error 4xx de crudOpOrBanner deja el banner sin recargar nada', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'DELETE /api/rec/2': failure(409, 'en uso') })
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('delb'))
    await waitFor(() => expect(screen.getByTestId('banner')).toHaveTextContent('en uso'))
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
    expect(screen.getByTestId('transacciones')).toHaveTextContent('0')
  })

  it('un error de red de accionOrBanner recarga y deja el banner', async () => {
    const user = userEvent.setup()
    const f = mockFetch()
    f.fn.mockImplementationOnce(() => Promise.reject(new TypeError('Failed to fetch')))
    renderWithProviders(<Harness />)
    await user.click(screen.getByText('actb'))
    await waitFor(() => expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1))
    await waitFor(() => expect(screen.getByTestId('banner')).toHaveTextContent('No se pudo conectar con el servidor'))
  })
})

describe('op_clave pendiente', () => {
  function Pendiente({ clave }: { clave: string | null }) {
    const { crudOp, accion } = useMutations()
    const { openModal } = useModal()
    const abrir = (fn: () => Promise<void>) => () => {
      openModal('Form', <div />, clave ?? undefined)
      void fn()
    }
    return (
      <>
        <button onClick={abrir(() => crudOp('tx', 'add', { fecha: '2026-08-01', tipo: 'gasto', categoria: 'c', descripcion: '', monto: 1, notas: '', tarjeta_id: null }))}>tx</button>
        <button onClick={abrir(() => accion((o) => registrarRendimiento(1, { monto: 3, capitaliza: false, notas: '', registrar_tx: true }, o)))}>rend</button>
        <button onClick={abrir(() => accion((o) => pausarRecurrente(2, false, o)))}>sinbody</button>
        <button onClick={abrir(() => crudOp('pasivo', 'add', { nombre: 'D' } as never))}>pasivoadd</button>
      </>
    )
  }

  it('se envía siempre que hay una clave pendiente, en el alta y en la acción', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/tx': {}, 'POST /api/inv/1/rendimiento': {} })
    renderWithProviders(<Pendiente clave="pasivo:1:2026-08-20" />)
    await user.click(screen.getByText('tx'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    await user.click(screen.getByText('rend'))
    await waitFor(() => expect(f.mutations()).toHaveLength(2))
    expect(f.mutations()[0]?.body).toMatchObject({ op_clave: 'pasivo:1:2026-08-20', monto: 1 })
    expect(f.mutations()[1]?.body).toEqual({ monto: 3, capitaliza: false, notas: '', registrar_tx: true, op_clave: 'pasivo:1:2026-08-20' })
  })

  it('sin clave pendiente no agrega nada, y una acción de pausa no lleva op_clave', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/tx': {}, 'POST /api/rec/2/pausar': {} })
    renderWithProviders(<Pendiente clave={null} />)
    await user.click(screen.getByText('tx'))
    await user.click(screen.getByText('sinbody'))
    await waitFor(() => expect(f.mutations()).toHaveLength(2))
    expect(f.mutations()[0]?.body).not.toHaveProperty('op_clave')
    expect(f.mutations()[1]?.body).toEqual({ activo: false })
  })

  it('op_clave solo viaja en tx, pago y rendimiento: nunca en el alta de otras entidades ni en pausar', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo': {}, 'POST /api/rec/2/pausar': {} })
    renderWithProviders(<Pendiente clave="pasivo:1:2026-08-20" />)
    await user.click(screen.getByText('pasivoadd'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    await user.click(screen.getByText('sinbody'))
    await waitFor(() => expect(f.mutations()).toHaveLength(2))
    expect(f.mutations()[0]?.body).toEqual({ nombre: 'D' })
    expect(f.mutations()[1]?.body).toEqual({ activo: false })
  })
})
