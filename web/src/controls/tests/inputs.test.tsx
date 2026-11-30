import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { beforeAll, describe, expect, it, vi } from 'vitest'
import { CrearTxToggle } from '@/controls/inputs/OpcionesRegistro'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { MoneyInput } from '@/controls/inputs/MoneyInput'
import { Select } from '@/controls/inputs/Select'
import { mockFetch } from '@/test/mockFetch'
import { precargarMeta, renderWithProviders } from '@/test/render'

beforeAll(precargarMeta)

const OPTS = [
  { value: 'a', label: 'Alfa' },
  { value: 'b', label: 'Beta' },
]

function SelectHarness() {
  const [v, setV] = useState('a')
  return (
    <>
      <Select value={v} onChange={setV} options={OPTS} />
      <output data-testid="v">{v}</output>
    </>
  )
}

describe('Select', () => {
  it('con un valor desconocido muestra la primera opción y no llama a onChange', () => {
    const onChange = vi.fn()
    renderWithProviders(<Select value="zzz" onChange={onChange} options={OPTS} id="s" />)
    expect(document.getElementById('s')).toHaveTextContent('Alfa')
    expect(onChange).not.toHaveBeenCalled()
  })

  it('el id va en el trigger, así que el label lo enfoca y lo nombra', () => {
    renderWithProviders(
      <>
        <label htmlFor="s">Letra</label>
        <Select value="a" onChange={() => undefined} options={OPTS} id="s" />
      </>,
    )
    expect(screen.getByLabelText('Letra').tagName).toBe('BUTTON')
  })

  it('Enter en el trigger abre, Enter en una opción elige y cierra', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SelectHarness />)
    const trigger = screen.getByRole('button', { name: /Alfa/ })
    trigger.focus()
    await user.keyboard('{Enter}')
    expect(document.querySelector('.cdd-menu')).toHaveClass('open')
    expect(screen.getByRole('listbox')).toHaveFocus()
    await user.keyboard('{ArrowDown}{Enter}')
    expect(screen.getByTestId('v')).toHaveTextContent('b')
    expect(document.querySelector('.cdd-menu')).not.toHaveClass('open')
    expect(trigger).toHaveTextContent('Beta')
    expect(trigger).toHaveFocus()
  })

  it('ARIA: el trigger apunta a la lista y la lista a la opción activa', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SelectHarness />)
    const trigger = screen.getByRole('button', { name: /Alfa/ })
    const lista = document.querySelector('.cdd-menu') as HTMLElement
    expect(trigger).toHaveAttribute('aria-controls', lista.id)
    expect(lista).not.toHaveAttribute('aria-activedescendant')
    await user.click(trigger)
    const [alfa, beta] = screen.getAllByRole('option')
    expect(lista).toHaveAttribute('aria-activedescendant', alfa?.id)
    expect(alfa).toHaveAttribute('aria-selected', 'true')
    await user.keyboard('{ArrowDown}')
    expect(lista).toHaveAttribute('aria-activedescendant', beta?.id)
    expect(beta).toHaveClass('active')
  })

  it('flechas, Home y End mueven la opción activa sin salirse de los límites', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SelectHarness />)
    await user.click(screen.getByRole('button', { name: /Alfa/ }))
    const lista = screen.getByRole('listbox')
    const [alfa, beta] = screen.getAllByRole('option')
    await user.keyboard('{ArrowUp}')
    expect(lista).toHaveAttribute('aria-activedescendant', alfa?.id)
    await user.keyboard('{End}')
    expect(lista).toHaveAttribute('aria-activedescendant', beta?.id)
    await user.keyboard('{ArrowDown}')
    expect(lista).toHaveAttribute('aria-activedescendant', beta?.id)
    await user.keyboard('{Home}')
    expect(lista).toHaveAttribute('aria-activedescendant', alfa?.id)
  })

  it('ArrowDown en el trigger abre y escribir una letra salta a la opción que empieza así', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SelectHarness />)
    screen.getByRole('button', { name: /Alfa/ }).focus()
    await user.keyboard('{ArrowDown}')
    expect(document.querySelector('.cdd-menu')).toHaveClass('open')
    await user.keyboard('b')
    expect(screen.getByRole('listbox')).toHaveAttribute('aria-activedescendant', screen.getByRole('option', { name: 'Beta' }).id)
    await user.keyboard('{Enter}')
    expect(screen.getByTestId('v')).toHaveTextContent('b')
  })

  it('Escape devuelve el foco al trigger y Tab cierra sin elegir', async () => {
    const user = userEvent.setup()
    renderWithProviders(
      <>
        <SelectHarness />
        <button type="button">Siguiente</button>
      </>,
    )
    const trigger = screen.getByRole('button', { name: /Alfa/ })
    await user.click(trigger)
    await user.keyboard('{Escape}')
    expect(trigger).toHaveFocus()
    await user.keyboard('{Enter}{ArrowDown}{Tab}')
    expect(document.querySelector('.cdd-menu')).not.toHaveClass('open')
    expect(screen.getByTestId('v')).toHaveTextContent('a')
  })

  it('Escape cierra el menú; click afuera también', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SelectHarness />)
    await user.click(screen.getByRole('button', { name: /Alfa/ }))
    expect(document.querySelector('.cdd-menu')).toHaveClass('open')
    await user.keyboard('{Escape}')
    expect(document.querySelector('.cdd-menu')).not.toHaveClass('open')
    await user.click(screen.getByRole('button', { name: /Alfa/ }))
    await user.click(document.body)
    expect(document.querySelector('.cdd-menu')).not.toHaveClass('open')
  })

  it('abrir uno cierra el otro', async () => {
    const user = userEvent.setup()
    renderWithProviders(
      <>
        <Select value="a" onChange={() => undefined} options={OPTS} />
        <Select value="b" onChange={() => undefined} options={OPTS} />
      </>,
    )
    const [t1, t2] = screen.getAllByRole('button', { expanded: false })
    await user.click(t1 as HTMLElement)
    await user.click(t2 as HTMLElement)
    const menus = document.querySelectorAll('.cdd-menu')
    expect(menus[0]).not.toHaveClass('open')
    expect(menus[1]).toHaveClass('open')
  })
})

describe('MoneyInput', () => {
  function Harness({ initial = '' }: { initial?: string }) {
    const [v, setV] = useState(initial)
    return <MoneyInput value={v} onChange={setV} id="m" />
  }

  it('inserta puntos de miles y descarta lo que no es dígito', async () => {
    const user = userEvent.setup()
    renderWithProviders(<Harness />)
    const input = document.getElementById('m') as HTMLInputElement
    await user.type(input, '1234567')
    expect(input.value).toBe('1.234.567')
    await user.clear(input)
    await user.type(input, 'a1b2,5,6')
    expect(input.value).toBe('1.256')
  })

  it('borrar un dígito del medio conserva el caret', async () => {
    const user = userEvent.setup()
    renderWithProviders(<Harness initial="1.234.567" />)
    const input = document.getElementById('m') as HTMLInputElement
    input.focus()
    input.setSelectionRange(3, 3)
    await user.keyboard('{Backspace}')
    expect(input.value).toBe('134.567')
    expect(input.selectionStart).toBe(1)
  })

  it('prefijo $ y inputmode numérico', () => {
    renderWithProviders(<Harness />)
    expect(document.querySelector('.money-pfx')).toHaveTextContent('$')
    expect(document.getElementById('m')).toHaveAttribute('inputmode', 'numeric')
  })
})

describe('CrearTxToggle', () => {
  it('textos fijos de las opciones de registro y checkbox controlado', async () => {
    const user = userEvent.setup()
    mockFetch({})
    function H() {
      const [c, setC] = useState(true)
      return <CrearTxToggle checked={c} onChange={setC} />
    }
    renderWithProviders(<H />)
    const box = await screen.findByLabelText('Registrar como nuevo en transacciones')
    expect(box).toBeChecked()
    expect(box).toHaveAttribute('id', 'm-es-nueva')
    expect(await screen.findByText('Desactiva si ya lo tenías antes de usar Moni.')).toBeInTheDocument()
    await user.click(box)
    expect(box).not.toBeChecked()
  })
})

describe('Select: teclado y select nativo', () => {
  it('Space elige la opción activa y cierra', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SelectHarness />)
    const trigger = screen.getByRole('button', { name: /Alfa/ })
    await user.click(trigger)
    await user.keyboard('{ArrowDown} ')
    expect(screen.getByTestId('v')).toHaveTextContent('b')
    expect(document.querySelector('.cdd-menu')).not.toHaveClass('open')
  })

  it('End salta a la última, Home a la primera y Enter elige', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SelectHarness />)
    await user.click(screen.getByRole('button', { name: /Alfa/ }))
    await user.keyboard('{End}')
    expect(document.querySelector('.cdd-option.active')).toHaveTextContent('Beta')
    await user.keyboard('{Home}{Enter}')
    expect(screen.getByTestId('v')).toHaveTextContent('a')
  })

  it('el select nativo oculto notifica el cambio con el valor elegido', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SelectHarness />)
    const nativo = document.querySelector<HTMLSelectElement>('select.cdd-native')!
    expect(nativo).toHaveAttribute('aria-hidden', 'true')
    await user.selectOptions(nativo, 'b')
    expect(screen.getByTestId('v')).toHaveTextContent('b')
    expect(screen.getByRole('button', { name: /Beta/ })).toBeInTheDocument()
  })
})

function MoneyFieldHarness({ hint }: { hint?: string }) {
  const [v, setV] = useState('')
  return <MoneyField id="m-monto" label="Monto" value={v} onChange={setV} hint={hint} />
}

describe('MoneyField', () => {
  it('asocia el label al input y formatea miles', async () => {
    renderWithProviders(<MoneyFieldHarness />)
    await userEvent.type(screen.getByLabelText('Monto'), '1234567')
    expect(screen.getByLabelText('Monto')).toHaveValue('1.234.567')
  })

  it('el hint es opcional', () => {
    const { rerender } = renderWithProviders(<MoneyFieldHarness />)
    expect(screen.queryByText('Ayuda')).toBeNull()
    rerender(<MoneyFieldHarness hint="Ayuda" />)
    expect(screen.getByText('Ayuda')).toBeInTheDocument()
  })
})
