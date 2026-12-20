import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { Desactualizado } from '@/components/Ayuda'
import { Panel, Resumen } from '@/components/Panel'
import { renderWithProviders } from '@/test/render'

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

describe('errores de vista', () => {
  it('Panel muestra el mensaje en vez del contenido', () => {
    renderWithProviders(
      <Panel id="p" titulo="T" error="Error 500">
        <p>contenido</p>
      </Panel>,
    )
    expect(screen.getByRole('alert')).toHaveTextContent('Error 500')
    expect(screen.queryByText('contenido')).toBeNull()
  })

  it('Resumen muestra el mensaje en vez del esqueleto', () => {
    renderWithProviders(<Resumen id="r" titulo="T" valor="1" segmentos={[]} color="bg-x" loaded={false} error="Sin conexión" />)
    expect(screen.getByRole('alert')).toHaveTextContent('Sin conexión')
  })

  it('dato acepta una Frase y la pinta atenuada, con sus partes con tono', () => {
    const dato = { partes: [{ texto: 'Debes ', tono: null }, { texto: '$5', tono: 'negativo' as const }] }
    renderWithProviders(<Resumen id="r" titulo="T" valor="1" loaded segmentos={[]} dato={dato} />)
    const frase = screen.getByText('$5').parentElement as HTMLElement
    expect(frase).toHaveClass('text-muted-foreground')
    expect(frase).toHaveTextContent('Debes $5')
    expect(screen.getByText('$5')).toHaveClass('font-semibold')
  })

  it('las opacidades de los segmentos vienen del backend', () => {
    renderWithProviders(<Resumen id="r" titulo="T" valor="1" loaded color="bg-x" segmentos={[{ key: 'a', label: 'A', valor: 10, opacidad: 0.3 }]} />)
    const punto = document.querySelector('#r li span[aria-hidden="true"]') as HTMLElement
    expect(punto.style.opacity).toBe('0.3')
  })
})
