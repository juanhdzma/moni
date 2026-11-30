import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { renderWithProviders } from '@/test/render'
import { expectLabels, modalBody } from '@/test/labels'
import { Pasivos } from '@/features/pasivos/index'
import { conResumen, full, installFakeDate } from './fixtures'

installFakeDate()

describe('labels', () => {
  const pagar = (name: string) => within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText(name)

  it('el form de pasivo se encuentra por sus labels', async () => {
    conResumen()
    const user = userEvent.setup()
    renderWithProviders(<Pasivos active />, { estado: full() })
    await user.click(screen.getByText('Nuevo pasivo'))
    expectLabels(modalBody(), {
      Nombre: 'm-nombre',
      'Monto del crédito (COP)': 'm-monto-ini',
      'Saldo actual (COP)': 'm-saldo',
      'Tasa (%)': 'm-tasa',
      'Cuota mensual (COP)': 'm-cuota',
      'Fecha inicio': 'm-fecha-ini',
      'Día de pago': 'm-dia-cuota',
    })
    expect(within(modalBody()).getByRole('group', { name: 'Tipo' })).toBeInTheDocument()
    await user.click(within(modalBody()).getByRole('button', { name: 'Tarjeta' }))
    expectLabels(modalBody(), { 'Cupo (COP)': 'm-cupo', Franquicia: 'm-franquicia' })
  })

  it('el form de pago se encuentra por sus labels', async () => {
    conResumen()
    const user = userEvent.setup()
    renderWithProviders(<Pasivos active />, { estado: full() })
    await user.click(await pagar('Pagar cuota'))
    expectLabels(modalBody(), {
      'Monto total pagado (COP)': 'm-monto',
      'Saldo capital después del pago (COP)': 'm-saldo-nuevo',
      'Fecha del pago (hoy si se omite)': 'm-fecha',
      'Notas (opcional)': 'm-notas',
    })
  })
})
