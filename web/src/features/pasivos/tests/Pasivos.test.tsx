import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { estado } from '@/test/factories'
import { renderWithProviders } from '@/test/render'
import { Pasivos } from '@/features/pasivos/index'
import { conResumen, credito, dialog, full, resumenCompleto, saldado, tarjeta, installFakeDate } from './fixtures'

installFakeDate()

describe('Pasivos render', () => {
  it('pide el resumen al backend y muestra totales, créditos, tarjetas y terminados', async () => {
    const f = conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    const cred = document.getElementById('pasivos-grid-credito') as HTMLElement
    expect(await within(cred).findByText('Crédito carro')).toBeInTheDocument()
    expect(f.callsTo('GET', '/api/pasivos/resumen')).toHaveLength(1)
    const total = document.getElementById('pasivos-total') as HTMLElement
    expect(within(total).getByText('Lo que debés')).toBeInTheDocument()
    expect(total).toHaveTextContent('$7.000.000')
    expect(total).toHaveTextContent('$500.000/mes en cuotas')
    expect(total).toHaveTextContent('$962.000 pagados en intereses')
    expect(total.textContent).not.toMatch(/~/)
    expect(within(total).getByRole('list', { name: 'De qué está hecho' })).toHaveTextContent('Crédito carro')
    expect(within(cred).getByText('~12m')).toBeInTheDocument()
    expect(within(cred).getByText('40,0% pagado')).toBeInTheDocument()
    expect(within(cred).getByText('$4.000.000')).toBeInTheDocument()
    expect(within(cred).getByTitle('Suma de los pagos registrados en Moni')).toBeInTheDocument()
    expect(await within(cred).findByText('Próxima cuota:')).toBeInTheDocument()
    const tar = document.getElementById('pasivos-grid-tarjeta') as HTMLElement
    expect(within(tar).getByText('Visa Oro')).toBeInTheDocument()
    expect(within(tar).getByText(/Disponible:/)).toHaveTextContent('$4.000.000')
    expect(within(tar).getByText(/Intereses pagados:/)).toBeInTheDocument()
    expect(within(tar).getByAltText('Visa')).toHaveAttribute('src', '/assets/franquicias/visa.svg')
    const term = document.getElementById('pasivos-terminados') as HTMLElement
    expect(within(term).getByText('Préstamos terminados')).toBeInTheDocument()
    expect(within(term).getByText('Saldada')).toBeInTheDocument()
    expect(within(term).getByText('capital pagado en total')).toBeInTheDocument()
    expect(within(term).getByText(/en intereses/)).toBeInTheDocument()
  })

  it('un pasivo en nivel medio pinta la barra con el tono alerta del backend', async () => {
    conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Crédito carro')
    expect(document.querySelector('#pasivos-grid-credito [aria-hidden="true"] > span')).toHaveClass('bg-alerta')
  })

  it('los botones de pago salen de meta.modos_pago filtrados por pasivo.modos_disponibles: el préstamo tiene los tres y la tarjeta no tiene cuota', async () => {
    conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    const credito = within(document.getElementById('pasivos-grid-credito') as HTMLElement)
    expect(await credito.findByRole('button', { name: 'Pagar cuota' })).toBeInTheDocument()
    expect(credito.getByRole('button', { name: 'Abonar' })).toBeInTheDocument()
    expect(credito.getByRole('button', { name: 'Liquidar' })).toBeInTheDocument()
    const tarjeta = within(document.getElementById('pasivos-grid-tarjeta') as HTMLElement)
    expect(await tarjeta.findByRole('button', { name: 'Abonar' })).toBeInTheDocument()
    expect(tarjeta.queryByRole('button', { name: 'Pagar cuota' })).toBeNull()
  })

  it('el color de las barras sale del tono que manda el backend', async () => {
    conResumen({
      ...resumenCompleto,
      creditos: [{ ...credito, nivel_progreso: 'alto', tono_progreso: 'positivo' }],
      tarjetas: [{ ...tarjeta, uso_pct: 95, tono_uso: 'negativo' }],
    })
    renderWithProviders(<Pasivos active />, { estado: full() })
    await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Crédito carro')
    const barraCred = document.querySelector('#pasivos-grid-credito [aria-hidden="true"] > span')
    const barraTar = document.querySelector('#pasivos-grid-tarjeta [aria-hidden="true"] > span')
    expect(barraCred).toHaveClass('bg-inversiones')
    expect(barraTar).toHaveClass('bg-pasivos')
  })

  it('antepone ~ cuando el backend marca los intereses como aproximados', async () => {
    conResumen({
      ...resumenCompleto,
      total_intereses: 420000,
      dato: { ...resumenCompleto.dato, intereses: '~$420.000' },
      creditos: [
        {
          ...credito,
          total_intereses: 0,
          frases: {
            ...credito.frases,
            columnas: [{ etiqueta: 'Intereses', texto: '~$420.000', ayuda: 'Estimado por amortización — todavía no hay pagos registrados', tono: 'pasivos' }],
          },
        },
      ],
      tarjetas: [],
      terminadas: [],
    })
    renderWithProviders(<Pasivos active />, { estado: full() })
    const cred = document.getElementById('pasivos-grid-credito') as HTMLElement
    const intereses = await within(cred).findByTitle(/Estimado por amortización/)
    expect(intereses).toHaveTextContent('~$420.000')
    expect(document.getElementById('pasivos-total')).toHaveTextContent('~$420.000 pagados en intereses')
  })

  it('empty states', async () => {
    const f = conResumen({ ...resumenCompleto, total: 0, total_intereses: 0, dato: { ...resumenCompleto.dato, intereses: null }, segmentos: [], creditos: [], tarjetas: [], terminadas: [], texto_vacio_creditos: { titulo: 'Sin créditos', texto: 'Agregá uno con el botón + de arriba.' } })
    renderWithProviders(<Pasivos active />)
    expect(await screen.findByText('Sin créditos')).toBeInTheDocument()
    expect(f.callsTo('GET', '/api/pasivos/resumen')).toHaveLength(1)
    expect(screen.getByText('Agregá uno con el botón + de arriba.')).toBeInTheDocument()
    expect(screen.getByText('Sin tarjetas')).toBeInTheDocument()
    expect(screen.getByText('Agregá una con el botón + de arriba.')).toBeInTheDocument()
    expect(document.getElementById('pasivos-terminados')?.children).toHaveLength(0)
    expect(document.getElementById('pasivos-total')).not.toHaveTextContent('pagados en intereses')
  })

  it('sin créditos activos pero con saldados', async () => {
    conResumen({ ...resumenCompleto, creditos: [], tarjetas: [], total: 0, segmentos: [] })
    renderWithProviders(<Pasivos active />, { estado: estado({ pasivos: [saldado] }) })
    expect(await screen.findByText('Sin créditos activos')).toBeInTheDocument()
    expect(screen.getByText('¡Todos los créditos están saldados!')).toBeInTheDocument()
  })

  it('tarjeta sin cupo', async () => {
    conResumen({
      ...resumenCompleto,
      tarjetas: [{ ...tarjeta, saldo_actual: 0, cupo: 0, total_intereses: 0, disponible: null, tiene_cupo: false, uso_pct: 0, frases: { ...tarjeta.frases, detalle: 'Sin cupo definido', intereses_texto: null, disponible_texto: null } }],
    })
    renderWithProviders(<Pasivos active />, { estado: full() })
    expect(await screen.findByText('Sin cupo definido')).toBeInTheDocument()
    expect(screen.queryByText(/Disponible:/)).toBeNull()
    expect(screen.queryByText(/Intereses pagados:/)).toBeNull()
  })

  it('los botones de las cards son alcanzables por teclado', async () => {
    const user = userEvent.setup()
    conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Crédito carro')
    const btn = screen.getAllByRole('button', { name: 'Editar' })[0] as HTMLElement
    btn.focus()
    expect(btn).toHaveFocus()
    await user.keyboard('{Enter}')
    expect(dialog()).toHaveTextContent('Editar pasivo')
  })

  it.each([
    ['pasivos-grid-credito', 'Pagar cuota', 'Pagar cuota · Crédito carro'],
    ['pasivos-grid-credito', 'Abonar', 'Abonar · Crédito carro'],
    ['pasivos-grid-credito', 'Liquidar', 'Liquidar · Crédito carro'],
    ['pasivos-grid-tarjeta', 'Abonar', 'Abonar · Visa Oro'],
    ['pasivos-grid-tarjeta', 'Liquidar', 'Liquidar · Visa Oro'],
  ])('%s: el botón %s abre el modo correspondiente', async (grid, boton, titulo) => {
    const user = userEvent.setup()
    conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Crédito carro')
    await user.click(within(document.getElementById(grid) as HTMLElement).getByRole('button', { name: boton }))
    expect(await within(dialog()).findByRole('button', { name: boton })).toBeInTheDocument()
    expect(dialog()).toHaveTextContent(titulo)
  })

  it('la card de crédito tiene los tres botones de pago y la de tarjeta no tiene Pagar cuota', async () => {
    conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    const credito = await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Crédito carro')
    expect(credito).toBeInTheDocument()
    const nombres = (id: string) => within(document.getElementById(id) as HTMLElement).getAllByRole('button').map((b) => b.textContent)
    expect(nombres('pasivos-grid-credito')).toEqual(['Pagar cuota', 'Abonar', 'Liquidar', 'Editar'])
    expect(nombres('pasivos-grid-tarjeta')).toEqual(['Abonar', 'Liquidar', 'Adelanto', 'Editar'])
  })
})
