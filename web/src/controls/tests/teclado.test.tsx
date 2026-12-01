import { act, fireEvent, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { DatePicker } from '@/controls/inputs/DatePicker'
import { Select } from '@/controls/inputs/Select'
import { renderWithProviders } from '@/test/render'

const OPTS = ['Alfa', 'Beta', 'Bebida', 'Bono'].map((label) => ({ value: label, label }))

function Letras() {
  const [v, setV] = useState('Alfa')
  return (
    <>
      <Select value={v} onChange={setV} options={OPTS} id="s" />
      <button type="button">fuera</button>
    </>
  )
}

const trigger = () => document.getElementById('s') as HTMLElement
const lista = () => document.querySelector('.cdd-menu') as HTMLElement
const activa = () => document.querySelector('.cdd-option.active')?.textContent
const tecla = (key: string, extra: Record<string, boolean> = {}) => fireEvent.keyDown(lista(), { key, ...extra })

afterEach(() => vi.useRealTimers())

describe('Select: teclado', () => {
  const abrir = () => {
    renderWithProviders(<Letras />)
    fireEvent.click(trigger())
  }

  it.each(['ArrowDown', 'ArrowUp'])('%s en el trigger abre la lista sin desplazar la página', (key) => {
    renderWithProviders(<Letras />)
    expect(fireEvent.keyDown(trigger(), { key })).toBe(false)
    expect(lista()).toHaveClass('open')
  })

  it('otras teclas en el trigger no abren', () => {
    renderWithProviders(<Letras />)
    expect(fireEvent.keyDown(trigger(), { key: 'b' })).toBe(true)
    expect(lista()).not.toHaveClass('open')
  })

  it('las flechas en la lista suben y bajan de a una y anulan el scroll', () => {
    abrir()
    expect(tecla('End')).toBe(false)
    expect(tecla('ArrowUp')).toBe(false)
    expect(activa()).toBe('Bebida')
    expect(tecla('ArrowDown')).toBe(false)
    expect(activa()).toBe('Bono')
    tecla('Home')
    tecla('ArrowDown')
    expect(activa()).toBe('Beta')
  })

  it('escribir seguido busca por el texto completo desde la opción activa', () => {
    vi.useFakeTimers()
    abrir()
    tecla('b')
    expect(activa()).toBe('Beta')
    tecla('e')
    expect(activa()).toBe('Beta')
    tecla('b')
    expect(activa()).toBe('Bebida')
  })

  it('a los 600 ms sigue la misma palabra y después empieza de nuevo, recorriendo las que empiezan igual', () => {
    vi.useFakeTimers()
    abrir()
    tecla('b')
    vi.advanceTimersByTime(600)
    tecla('o')
    expect(activa()).toBe('Bono')
    for (const esperada of ['Beta', 'Bebida', 'Bono']) {
      vi.advanceTimersByTime(601)
      tecla('b')
      expect(activa()).toBe(esperada)
    }
  })

  it('una letra sin coincidencia o con Ctrl, Meta o Alt no mueve la opción activa', () => {
    abrir()
    for (const mod of ['ctrlKey', 'metaKey', 'altKey']) expect(tecla('b', { [mod]: true })).toBe(true)
    expect(tecla('Shift')).toBe(true)
    expect(activa()).toBe('Alfa')
    tecla('z')
    expect(activa()).toBe('Alfa')
  })

  it('una tecla con nombre no ensucia lo escrito y las mayúsculas también buscan', () => {
    vi.useFakeTimers()
    abrir()
    tecla('Shift')
    tecla('B')
    expect(activa()).toBe('Beta')
  })

  it('abre parado en la opción elegida y un segundo clic en el trigger cierra', () => {
    renderWithProviders(<Select value="Bono" onChange={() => undefined} options={OPTS} id="s" />)
    fireEvent.click(trigger())
    expect(activa()).toBe('Bono')
    fireEvent.click(trigger())
    expect(lista()).not.toHaveClass('open')
  })

  it('Tab cierra la lista', () => {
    abrir()
    tecla('Tab')
    expect(lista()).not.toHaveClass('open')
  })

  it('el mouse mueve la opción activa', () => {
    abrir()
    fireEvent.mouseMove(screen.getByRole('option', { name: 'Bono' }))
    expect(activa()).toBe('Bono')
  })

  it('perder el foco hacia fuera cierra; volver al trigger no', () => {
    abrir()
    act(() => trigger().focus())
    expect(lista()).toHaveClass('open')
    act(() => lista().focus())
    act(() => screen.getByText('fuera').focus())
    expect(lista()).not.toHaveClass('open')
  })
})

describe('DatePicker: segundo clic y foco', () => {
  const montar = () => {
    renderWithProviders(
      <>
        <DatePicker value="2026-08-05" onChange={() => undefined} />
        <button type="button">fuera</button>
      </>,
    )
    return screen.getByRole('button', { name: /05\/08\/2026/ })
  }
  const panel = () => document.querySelector('.cdp-panel') as HTMLElement

  it('un segundo clic en el trigger lo cierra', async () => {
    const user = userEvent.setup()
    const boton = montar()
    await user.click(boton)
    expect(panel()).toHaveClass('open')
    await user.click(boton)
    expect(panel()).not.toHaveClass('open')
    expect(boton).toHaveAttribute('aria-expanded', 'false')
  })

  it('las flechas en la grilla anulan el scroll de la página', async () => {
    const user = userEvent.setup()
    await user.click(montar())
    for (const key of ['ArrowDown', 'ArrowUp', 'ArrowLeft', 'ArrowRight']) {
      expect(fireEvent.keyDown(document.activeElement as HTMLElement, { key })).toBe(false)
    }
  })

  it('moverse dentro no lo cierra; llevar el foco fuera sí, sin robarlo', async () => {
    const user = userEvent.setup()
    await user.click(montar())
    act(() => screen.getByRole('button', { name: 'Mes siguiente' }).focus())
    expect(panel()).toHaveClass('open')
    const fuera = screen.getByText('fuera')
    act(() => fuera.focus())
    expect(panel()).not.toHaveClass('open')
    expect(fuera).toHaveFocus()
  })
})
