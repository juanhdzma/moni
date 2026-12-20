import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { DEFAULT, CDT, mockInv, setup, installFakeClock } from './fixtures'
import { modal } from '@/test/ui'

installFakeClock()

describe('render', () => {
  it('resumen y tarjetas', async () => {
    mockInv()
    await setup()
    expect(document.getElementById('seccion-inversiones')).toHaveTextContent('1.460.000')
    const fija = document.getElementById('inv-grid-fija') as HTMLElement
    expect(within(fija).getByText('CDT Uno')).toBeInTheDocument()
    expect(fija).toHaveTextContent('12,00% EA')
    expect(fija).toHaveTextContent('Desde')
    expect(await within(fija).findByRole('button', { name: 'Rendimiento' })).toBeInTheDocument()
    const variable = document.getElementById('inv-grid-variable') as HTMLElement
    expect(await within(variable).findByRole('button', { name: 'Actualizar' })).toBeInTheDocument()
    expect(variable).toHaveTextContent('Valor sin actualizar hace más de 1 mes')
    expect(fija).not.toHaveTextContent('Valor sin actualizar')
  })

  it('próximo pago de una mensual', async () => {
    mockInv()
    await setup([{ ...CDT, pago: 'mensual', dia_pago: 15, proximo_pago: { texto: 'en 3d' } }])
    expect(document.getElementById('inv-grid-fija')).toHaveTextContent('en 3d')
  })

  it('sin inversiones no pinta la sección', async () => {
    mockInv()
    await setup([])
    expect(document.getElementById('seccion-inversiones')).toBeNull()
  })

  it('con un solo tipo no separa en Fijas y Variables', async () => {
    mockInv()
    await setup([DEFAULT[0]!])
    expect(document.getElementById('inv-grid-variable')).toBeNull()
    expect(screen.queryByRole('heading', { name: 'Fijas' })).toBeNull()
  })

  it('botones accesibles por teclado', async () => {
    const user = userEvent.setup()
    await setup()
    const fija = document.getElementById('inv-grid-fija') as HTMLElement
    const btn = within(fija).getByRole('button', { name: 'Editar' })
    btn.focus()
    await user.keyboard('{Enter}')
    expect(modal().getByText('Editar inversión')).toBeInTheDocument()
  })
})
