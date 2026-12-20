import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { Tarjeta } from '@/components/Tarjeta'
import { renderWithProviders } from '@/test/render'

function conAcciones() {
  renderWithProviders(
    <>
      <Tarjeta className="x" nombre="Casa" principal={{ label: 'Editar', onClick: () => {} }} otras={[{ label: 'Vender', onClick: () => {} }]}>
        cuerpo
      </Tarjeta>
      <button>fuera</button>
    </>,
  )
  return screen.getByRole('button', { name: 'Más acciones' })
}

describe('Tarjeta: menú de más acciones', () => {
  it('abre y cierra con el botón', async () => {
    const user = userEvent.setup()
    const mas = conAcciones()
    expect(mas).toHaveAttribute('aria-expanded', 'false')
    await user.click(mas)
    expect(mas).toHaveAttribute('aria-expanded', 'true')
    expect(screen.getByRole('button', { name: 'Vender' })).toBeVisible()
  })

  it('Escape lo cierra y devuelve el foco al botón', async () => {
    const user = userEvent.setup()
    const mas = conAcciones()
    await user.click(mas)
    await user.keyboard('{Tab}')
    expect(screen.getByRole('button', { name: 'Vender' })).toHaveFocus()
    await user.keyboard('{Escape}')
    expect(mas).toHaveAttribute('aria-expanded', 'false')
    expect(mas).toHaveFocus()
  })

  it('se cierra al perder el foco hacia fuera de la tarjeta', async () => {
    const user = userEvent.setup()
    const mas = conAcciones()
    await user.click(mas)
    await user.click(screen.getByRole('button', { name: 'fuera' }))
    expect(mas).toHaveAttribute('aria-expanded', 'false')
  })
})
