import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { Cartera } from '@/features/cartera'
import { mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import type { Cartera as Datos } from '@/types'

const datos: Datos = {
  registrada: true, saldo: 900000, texto: '$900.000', tono: 'cartera', titulo: 'Cartera', detalle: 'Efectivo y cuentas',
  boton: 'Actualizar saldo', titulo_modal: 'Saldo en cartera', label: 'Lo que tienes hoy', ayuda: '',
}

describe('Cartera', () => {
  it('pinta el saldo del backend y manda el nuevo con PUT', async () => {
    const f = mockFetch({ 'GET /api/cartera': datos, 'PUT /api/cartera': datos })
    renderWithProviders(<Cartera />)
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Actualizar saldo' }))
    expect(document.getElementById('seccion-cartera')).toHaveTextContent('900.000')
    const campo = await screen.findByLabelText(/Lo que tienes hoy/)
    await user.clear(campo)
    await user.type(campo, '1500000')
    await user.click(screen.getByRole('button', { name: 'Guardar' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'PUT', url: '/api/cartera', body: { saldo: 1500000 }, headers: { 'X-Moni-Request': '1' } })
  })

  it('sin registrar no pinta la sección', async () => {
    const f = mockFetch()
    renderWithProviders(<Cartera />)
    await waitFor(() => expect(f.callsTo('GET', '/api/cartera')).toHaveLength(1))
    await waitFor(() => expect(document.getElementById('seccion-cartera')).toBeNull())
  })
})
