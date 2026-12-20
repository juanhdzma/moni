import { act, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it } from 'vitest'
import { estado } from '@/test/factories'
import { renderWithProviders } from '@/test/render'
import { moverDia, sumarMeses } from '@/controls/inputs/calendario'
import { DatePicker } from '@/controls/inputs/DatePicker'

describe('DatePicker', () => {
  function H({ initial = '2026-08-05' }) {
    const [v, setV] = useState(initial)
    return (
      <>
        <DatePicker value={v} onChange={setV} />
        <output data-testid="v">{v}</output>
      </>
    )
  }

  it('elegir un día confirma y cierra', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H />)
    await user.click(screen.getByRole('button', { name: /05\/08\/2026/ }))
    expect(document.querySelector('.cdp-panel')).toHaveClass('open')
    expect(document.querySelector('.cdp-month')).toHaveTextContent('Agosto de 2026')
    await user.click(screen.getByRole('button', { name: /, 20 de agosto de 2026$/ }))
    expect(screen.getByTestId('v')).toHaveTextContent('2026-08-20')
    expect(document.querySelector('.cdp-panel')).not.toHaveClass('open')
  })

  it('vacío arranca en estado.hoy, marca el día actual y Hoy lo elige', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H initial="2026-03-05" />, { estado: estado({ hoy: '2026-08-20' }) })
    await user.click(screen.getByRole('button', { name: /05\/03\/2026/ }))
    await user.click(screen.getByText('Hoy'))
    expect(screen.getByTestId('v')).toHaveTextContent('2026-08-20')
    await user.click(screen.getByRole('button', { name: /20\/08\/2026/ }))
    expect(document.querySelector('.cdp-day.today')).toHaveTextContent('20')
  })

  it('sin valor el selector abre en el mes de estado.hoy', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H initial="" />, { estado: estado({ hoy: '2026-08-20' }) })
    await user.click(screen.getByRole('button', { name: 'Seleccionar fecha' }))
    expect(document.querySelector('.cdp-month')).toHaveTextContent('Agosto de 2026')
  })

  it('con estado.hoy vacío no abre un calendario con fecha inválida', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H initial="" />, { estado: estado({ hoy: '' }) })
    await user.click(screen.getByRole('button', { name: 'Seleccionar fecha' }))
    expect(document.querySelector('.cdp-panel')).not.toHaveClass('open')
    expect(screen.getByTestId('v')).toHaveTextContent('')
  })

  it('navegar de mes y Escape cancela sin confirmar', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H />)
    await user.click(screen.getByRole('button', { name: /05\/08\/2026/ }))
    await user.click(screen.getByLabelText('Mes siguiente'))
    expect(document.querySelector('.cdp-month')).toHaveTextContent('Septiembre de 2026')
    await user.keyboard('{Escape}')
    expect(document.querySelector('.cdp-panel')).not.toHaveClass('open')
    expect(screen.getByTestId('v')).toHaveTextContent('2026-08-05')
  })

  it('un valor viejo con hora se muestra y se confirma como día', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H initial="2026-08-05T07:09" />)
    await user.click(screen.getByRole('button', { name: /05\/08\/2026/ }))
    expect(screen.queryByLabelText('Hora')).toBeNull()
    await user.click(screen.getByRole('button', { name: /, 12 de agosto de 2026$/ }))
    expect(screen.getByTestId('v')).toHaveTextContent(/^2026-08-12$/)
  })

  it('ARIA: el panel es un dialog, el día elegido va pressed y hoy lleva aria-current', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H />, { estado: estado({ hoy: '2026-08-20' }) })
    const trigger = screen.getByRole('button', { name: /05\/08\/2026/ })
    expect(trigger).toHaveAttribute('aria-haspopup', 'dialog')
    await user.click(trigger)
    const panel = screen.getByRole('dialog', { name: 'Elegir fecha' })
    expect(trigger).toHaveAttribute('aria-controls', panel.id)
    expect(screen.getByRole('button', { name: /, 5 de agosto de 2026$/ })).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByRole('button', { name: /, 6 de agosto de 2026$/ })).toHaveAttribute('aria-pressed', 'false')
    expect(screen.getByRole('button', { name: /, 20 de agosto de 2026$/ })).toHaveAttribute('aria-current', 'date')
  })

  it('al abrir mueve el foco al día elegido y las flechas lo recorren entre meses', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H initial="2026-08-31" />)
    await user.click(screen.getByRole('button', { name: /31\/08\/2026/ }))
    expect(screen.getByRole('button', { name: /, 31 de agosto de 2026$/ })).toHaveFocus()
    await user.keyboard('{ArrowRight}')
    expect(screen.getByRole('button', { name: /, 1 de septiembre de 2026$/ })).toHaveFocus()
    expect(document.querySelector('.cdp-month')).toHaveTextContent('Septiembre de 2026')
    await user.keyboard('{ArrowDown}')
    expect(screen.getByRole('button', { name: /, 8 de septiembre de 2026$/ })).toHaveFocus()
    await user.keyboard('{PageUp}')
    expect(screen.getByRole('button', { name: /, 8 de agosto de 2026$/ })).toHaveFocus()
    await user.keyboard('{Home}')
    expect(screen.getByRole('button', { name: /, 3 de agosto de 2026$/ })).toHaveFocus()
    await user.keyboard('{End}')
    expect(screen.getByRole('button', { name: /, 9 de agosto de 2026$/ })).toHaveFocus()
    await user.keyboard('{Enter}')
    expect(screen.getByTestId('v')).toHaveTextContent('2026-08-09')
  })

  it('solo el día con foco entra en el orden de Tab y Escape devuelve el foco al trigger', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H />)
    const trigger = screen.getByRole('button', { name: /05\/08\/2026/ })
    await user.click(trigger)
    const dias = document.querySelectorAll<HTMLElement>('.cdp-day')
    expect([...dias].filter((d) => d.tabIndex === 0)).toHaveLength(1)
    await user.keyboard('{Escape}')
    expect(trigger).toHaveFocus()
  })
})

describe('DatePicker: fecha opcional', () => {
  function H({ borrable }: { borrable?: boolean }) {
    const [v, setV] = useState('')
    return (
      <>
        <DatePicker value={v} onChange={setV} borrable={borrable} />
        <output data-testid="v">{v}</output>
        <button type="button">fuera</button>
      </>
    )
  }

  it('cerrar una fecha vacía con Escape, clic afuera o perdiendo el foco no la llena', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H />, { estado: estado({ hoy: '2026-08-20' }) })
    const trigger = screen.getByRole('button', { name: 'Seleccionar fecha' })
    await user.click(trigger)
    expect(document.querySelectorAll('.cdp-day.sel')).toHaveLength(0)
    await user.keyboard('{Escape}')
    await user.click(trigger)
    await user.click(screen.getByText('fuera'))
    expect(document.querySelector('.cdp-panel')).not.toHaveClass('open')
    await user.click(trigger)
    act(() => screen.getByText('fuera').focus())
    expect(screen.getByTestId('v')).toHaveTextContent(/^$/)
  })

  it('Borrar vacía la fecha elegida y solo aparece si es borrable y hay valor', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H borrable />, { estado: estado({ hoy: '2026-08-20' }) })
    await user.click(screen.getByRole('button', { name: 'Seleccionar fecha' }))
    expect(screen.queryByRole('button', { name: 'Borrar' })).toBeNull()
    await user.click(screen.getByText('Hoy'))
    await user.click(screen.getByRole('button', { name: /20\/08\/2026/ }))
    await user.click(screen.getByRole('button', { name: 'Borrar' }))
    expect(screen.getByTestId('v')).toHaveTextContent(/^$/)
    expect(document.querySelector('.cdp-panel')).not.toHaveClass('open')
  })
})

describe('calendario', () => {
  it('sumarMeses recorta el día al largo del mes y moverDia cruza de año', () => {
    expect(sumarMeses({ y: 2026, m: 0, d: 31 }, 1)).toEqual({ y: 2026, m: 1, d: 28 })
    expect(sumarMeses({ y: 2026, m: 0, d: 15 }, -1)).toEqual({ y: 2025, m: 11, d: 15 })
    expect(moverDia({ y: 2026, m: 11, d: 31 }, 'ArrowRight')).toEqual({ y: 2027, m: 0, d: 1 })
  })
})

describe('DatePicker: celdas y navegación', () => {
  function H({ initial }: { initial: string }) {
    const [v, setV] = useState(initial)
    return <DatePicker value={v} onChange={setV} />
  }
  const dias = () => [...document.querySelectorAll<HTMLElement>('.cdp-day')]

  it('febrero 2026: 42 celdas, enero atenuado al inicio, solo el 20 es sel y solo el 14 es today', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H initial="2026-02-20" />, { estado: estado({ hoy: '2026-02-14' }) })
    await user.click(screen.getByRole('button', { name: /20\/02\/2026/ }))
    expect(dias()).toHaveLength(42)
    expect(dias().slice(0, 6).map((d) => d.textContent)).toEqual(['26', '27', '28', '29', '30', '31'])
    expect(dias().slice(0, 6).every((d) => d.classList.contains('dim'))).toBe(true)
    expect(dias()[6]).toHaveTextContent('1')
    expect(dias()[6]).not.toHaveClass('dim')
    expect(dias().filter((d) => d.classList.contains('sel')).map((d) => d.textContent)).toEqual(['20'])
    expect(dias().filter((d) => d.classList.contains('today')).map((d) => d.textContent)).toEqual(['14'])
    expect(dias().filter((d) => !d.classList.contains('dim'))).toHaveLength(28)
  })

  it('Mes anterior en enero cae en diciembre del año anterior y Mes siguiente en diciembre en enero', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H initial="2026-01-31" />)
    await user.click(screen.getByRole('button', { name: /31\/01\/2026/ }))
    await user.click(screen.getByLabelText('Mes anterior'))
    expect(document.querySelector('.cdp-month')).toHaveTextContent('Diciembre de 2025')
    await user.click(screen.getByLabelText('Mes siguiente'))
    await user.click(screen.getByLabelText('Mes siguiente'))
    expect(document.querySelector('.cdp-month')).toHaveTextContent('Febrero de 2026')
    expect(dias().filter((d) => !d.classList.contains('dim'))).toHaveLength(28)
  })

  it('diciembre pasa a enero del año siguiente', async () => {
    const user = userEvent.setup()
    renderWithProviders(<H initial="2026-12-10" />)
    await user.click(screen.getByRole('button', { name: /10\/12\/2026/ }))
    await user.click(screen.getByLabelText('Mes siguiente'))
    expect(document.querySelector('.cdp-month')).toHaveTextContent('Enero de 2027')
  })
})
