import { fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { tx } from '@/test/factories'
import { failure, mockFetch } from '@/test/mockFetch'
import { META } from '@/test/meta'
import { renderWithProviders } from '@/test/render'
import { TxForm } from '@/features/transacciones/forms/TxForm'
import { openTxForm } from '@/features/transacciones/forms/openers'
import { useOpenerCtx } from '@/shell/hooks/acciones/openers'

afterEach(() => vi.unstubAllGlobals())

function Abrir() {
  const ctx = useOpenerCtx()
  return <button onClick={() => openTxForm(ctx)}>abrir</button>
}

describe('CamposTx', () => {
  it('limita la descripción con meta.limites.descripcion', async () => {
    mockFetch()
    renderWithProviders(<TxForm tx={null} />)
    await waitFor(() => expect(document.getElementById('m-desc')).toHaveAttribute('maxlength', String(META.limites.descripcion)))
  })

  it('al editar, la fecha y las notas cambiadas llegan en el PUT', async () => {
    const f = mockFetch({
      'PUT /api/tx/9': {},
      'GET /api/tx/opciones': {
        tarjetas: [], categorias: { gasto: ['Mercado'], ingreso: [] }, categoria_default: { gasto: 'Mercado', ingreso: '' },
        inicial: { tipo: 'gasto', categoria: 'Mercado', tarjeta_id: null, fecha: '2026-03-10' },
      },
    })
    const user = userEvent.setup()
    renderWithProviders(<TxForm tx={tx('gasto', 'Mercado', 100, { id: 9, fecha: '2026-03-10' })} />)
    await screen.findByRole('button', { name: 'Guardar cambios' })
    fireEvent.change(document.querySelector('.cdp-native') as HTMLElement, { target: { value: '2026-02-01' } })
    await user.type(document.getElementById('m-notas') as HTMLElement, ' nueva ')
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'PUT', url: '/api/tx/9' })
    expect(f.mutations()[0]?.body).toEqual({
      fecha: '2026-02-01', tipo: 'gasto', categoria: 'Mercado', descripcion: '', monto: 100, notas: 'nueva', tarjeta_id: null,
    })
  })

  it('Enter al crear una categoría solo la crea: no guarda el movimiento', async () => {
    const f = mockFetch({ 'POST /api/categorias': { gasto: ['Mascotas'], ingreso: [] } })
    const user = userEvent.setup()
    renderWithProviders(<TxForm tx={null} />)
    await user.click(await screen.findByRole('button', { name: 'Agregar categoría' }))
    await user.type(document.getElementById('new-cat-name') as HTMLElement, 'Mascotas{Enter}')
    await waitFor(() => expect(f.callsTo('POST', '/api/categorias')).toHaveLength(1))
    expect(f.callsTo('POST', '/api/tx')).toHaveLength(0)
  })

  it('si crear la categoría falla, el error sale en el formulario y lo escrito se conserva', async () => {
    mockFetch({ 'POST /api/categorias': failure(409, 'Esa categoría ya existe') })
    const user = userEvent.setup()
    renderWithProviders(<Abrir />)
    await user.click(screen.getByText('abrir'))
    await user.click(await screen.findByRole('button', { name: 'Agregar categoría' }))
    const campo = document.getElementById('new-cat-name') as HTMLInputElement
    await user.type(campo, 'Mascotas{Enter}')
    await waitFor(() => expect(document.querySelector('.form-status.err')).toHaveTextContent('Esa categoría ya existe'))
    expect(campo).toBeInTheDocument()
    expect(campo).toHaveValue('Mascotas')
  })
})
