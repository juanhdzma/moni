import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { Desactualizado } from '@/components/Ayuda'

describe('Desactualizado', () => {
  it('shows the explanation on tap and hides it on blur', async () => {
    render(<Desactualizado texto="Valor sin actualizar hace más de 1 mes" />)
    const tip = screen.getByRole('tooltip', { hidden: true })
    expect(tip).toHaveClass('sr-only')
    await userEvent.click(screen.getByRole('button'))
    expect(tip).not.toHaveClass('sr-only')
    await userEvent.tab()
    expect(tip).toHaveClass('sr-only')
  })

  it('closes with Escape and with a tap outside', async () => {
    render(<Desactualizado texto="Valor viejo" />)
    const tip = screen.getByRole('tooltip', { hidden: true })
    await userEvent.click(screen.getByRole('button'))
    await userEvent.keyboard('{Escape}')
    expect(tip).toHaveClass('sr-only')
    await userEvent.click(screen.getByRole('button'))
    fireEvent.pointerDown(document.body)
    expect(tip).toHaveClass('sr-only')
  })
})
