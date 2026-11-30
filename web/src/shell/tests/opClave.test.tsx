import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { ESTADO_INICIAL, mockFetch, invalido, failure } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { ProximasOperaciones } from '@/features/dashboard/components/ProximasOperaciones'
import { useModal } from '@/shell/providers/ModalProvider'
import { pagarPasivo } from '@/lib/api'
import type { PasivoPago } from '@/types'
import { useMutations } from '@/shell/hooks/acciones/useMutations'

const PAGO: PasivoPago = { modo: 'cuota', total_pagado: 9, notas: '', registrar_tx: true }

afterEach(() => vi.unstubAllGlobals())

describe('op_clave: alcance y orden', () => {
  function Orden({ clave, leerPendiente }: { clave: string | null; leerPendiente: { fn: () => string | null } }) {
    const { crudOp, accion } = useMutations()
    const { pendingOpClave, openModal } = useModal()
    leerPendiente.fn = pendingOpClave
    return (
      <>
        <button onClick={() => openModal('Form', <div />, clave ?? undefined)}>abrir</button>
        <button onClick={() => void crudOp('tx', 'update', { id: 4, fecha: '2026-08-01', tipo: 'gasto', categoria: 'c', descripcion: '', monto: 1, notas: '', tarjeta_id: null }).catch(() => undefined)}>put</button>
        <button onClick={() => void crudOp('tx', 'delete', { id: 4 }).catch(() => undefined)}>del</button>
        <button onClick={() => void accion((o) => pagarPasivo(1, PAGO, o)).catch(() => undefined)}>pago</button>
      </>
    )
  }

  const montar = (clave: string | null) => {
    const leer = { fn: (): string | null => 'sin-montar' }
    renderWithProviders(<Orden clave={clave} leerPendiente={leer} />)
    return leer
  }

  it('update y delete nunca llevan op_clave aunque haya una pendiente', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'PUT /api/tx/4': {}, 'DELETE /api/tx/4': null })
    montar('pasivo:1:2026-08-20')
    await user.click(screen.getByText('abrir'))
    await user.click(screen.getByText('put'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    await user.click(screen.getByText('abrir'))
    await user.click(screen.getByText('del'))
    await waitFor(() => expect(f.mutations()).toHaveLength(2))
    expect(f.mutations()[0]?.body).not.toHaveProperty('op_clave')
    expect(f.mutations()[1]?.body).toBeUndefined()
  })

  it('una clave vacía no agrega op_clave', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo/1/pago': {} })
    montar('')
    await user.click(screen.getByText('abrir'))
    await user.click(screen.getByText('pago'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]?.body).toEqual(PAGO)
  })

  it('en éxito el body lleva la clave, closeModal la limpia y recién después se recarga', async () => {
    const user = userEvent.setup()
    let pendienteAlRecargar: string | null | undefined
    const leer = { fn: (): string | null => 'sin-montar' }
    const f = mockFetch({
      'POST /api/pasivo/1/pago': new Response('{}', { status: 200, headers: { 'Content-Type': 'application/json' } }),
      'GET /api/bootstrap': () => {
        pendienteAlRecargar = leer.fn()
        return ESTADO_INICIAL
      },
    })
    renderWithProviders(<Orden clave="pasivo:1:2026-08-20" leerPendiente={leer} />)
    await user.click(screen.getByText('abrir'))
    expect(leer.fn()).toBe('pasivo:1:2026-08-20')
    await user.click(screen.getByText('pago'))
    await waitFor(() => expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1))
    expect(f.mutations()[0]?.body).toEqual({ ...PAGO, op_clave: 'pasivo:1:2026-08-20' })
    expect(pendienteAlRecargar).toBeNull()
    await waitFor(() => expect(document.getElementById('modal-overlay')).not.toHaveClass('open'))
  })

  it('abrir otro modal no hereda la clave del anterior', async () => {
    const user = userEvent.setup()
    function Dos() {
      const { openModal, pendingOpClave } = useModal()
      const [leida, setLeida] = useState('sin leer')
      return (
        <>
          <button onClick={() => openModal('Pago', <div />, 'pasivo:1:2026-08-20')}>con</button>
          <button onClick={() => { openModal('Movimiento', <div />); setLeida(String(pendingOpClave())) }}>sin</button>
          <output>{leida}</output>
        </>
      )
    }
    renderWithProviders(<Dos />)
    await user.click(screen.getByText('con'))
    await user.click(screen.getByText('sin'))
    expect(screen.getByRole('status')).toHaveTextContent('null')
  })

  it('si falla la carga de la fila, la clave no queda pendiente', async () => {
    const user = userEvent.setup()
    const leer = { fn: (): string | null => 'sin-montar' }
    function Sonda() {
      leer.fn = useModal().pendingOpClave
      return <ProximasOperaciones />
    }
    const f = mockFetch({
      'GET /api/proximas-operaciones': {
        items: [{ clave: 'pasivo:1:2026-08-20', tipo: 'pasivo', fuente_id: 1, fecha: '2026-08-20', dia: 20, mes_corto: 'ago', etiqueta: 'Banco', aria_omitir: 'Omitir Banco', aria_registrar: 'Registrar Banco', sub: 'Cuota', monto: -1, monto_tono: 'negativo', monto_signo: '−', sin_monto: false, texto_dias: 'hoy', vencida: false }],
        extra: [], texto_ver_todas: null, texto_ver_menos: null, frase: null, texto_vacio: '',
      },
      'GET /api/pasivo/1': failure(500, 'boom'),
    })
    renderWithProviders(<Sonda />)
    await user.click(await screen.findByRole('button', { name: 'Registrar Banco' }))
    await waitFor(() => expect(f.callsTo('GET', '/api/pasivo/1')).toHaveLength(1))
    expect(leer.fn()).toBeNull()
  })

  it('si la mutación falla la clave sigue pendiente, el modal abierto y no se recarga', async () => {
    const user = userEvent.setup()
    const leer = { fn: (): string | null => 'sin-montar' }
    const f = mockFetch({ 'POST /api/pasivo/1/pago': invalido('mal') })
    renderWithProviders(<Orden clave="pasivo:1:2026-08-20" leerPendiente={leer} />)
    await user.click(screen.getByText('abrir'))
    await user.click(screen.getByText('pago'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(leer.fn()).toBe('pasivo:1:2026-08-20')
    expect(document.getElementById('modal-overlay')).toHaveClass('open')
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(0)
  })
})
