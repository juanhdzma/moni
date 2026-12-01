import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { renderWithProviders } from '@/test/render'
import { Pasivos } from '@/features/pasivos/index'
import { abrirAcciones } from '@/test/ui'
import { conResumen, credito, dialog, full, resumenCompleto, tarjeta, installFakeDate } from './fixtures'

installFakeDate()

describe('Pasivos render', () => {
  it('pide el resumen al backend y muestra totales, créditos, tarjetas y terminados', async () => {
    const f = conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    const cred = document.getElementById('pasivos-grid-credito') as HTMLElement
    expect(await within(cred).findByText('Crédito carro')).toBeInTheDocument()
    expect(f.callsTo('GET', '/api/pasivos/resumen')).toHaveLength(1)
    const total = document.getElementById('pasivos-total') as HTMLElement
    expect(within(total).getByText('Lo que debes')).toBeInTheDocument()
    expect(total).toHaveTextContent('$7.000.000')
    expect(total).toHaveTextContent('$500.000/mes en cuotas')
    expect(total).toHaveTextContent('$962.000 pagados en intereses')
    expect(total.textContent).not.toMatch(/~/)
    expect(within(total).getByRole('list', { name: 'De qué está hecho' })).toHaveTextContent('Crédito carro')
    expect(within(cred).getByText('~12m')).toBeInTheDocument()
    expect(within(cred).getByText('40,0% pagado')).toBeInTheDocument()
    expect(within(cred).getByText('$4.000.000')).toBeInTheDocument()
    expect(within(cred).getByRole('tooltip', { hidden: true })).toHaveTextContent('Suma de los pagos registrados en Moni')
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

  it('una tarjeta con saldo a favor pinta el texto, la nota y el tono del backend', async () => {
    const favor = { ...tarjeta, saldo_actual: -5000, frases: { ...tarjeta.frases, saldo_texto: '$5.000', saldo_nota: 'Saldo a favor', saldo_tono: 'positivo' as const } }
    conResumen({ ...resumenCompleto, tarjetas: [favor] })
    renderWithProviders(<Pasivos active />, { estado: full() })
    const tar = within(document.getElementById('pasivos-grid-tarjeta') as HTMLElement)
    expect(await tar.findByText('Saldo a favor')).toHaveClass('text-inversiones-text')
    expect(tar.getByText('$5.000')).toHaveClass('text-inversiones-text')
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
    expect(credito.queryByRole('button', { name: 'Abonar' })).toBeNull()
    await within(document.getElementById('pasivos-grid-tarjeta') as HTMLElement).findByText('Visa Oro')
    abrirAcciones()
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
      dato: { partes: [{ texto: '~$420.000', tono: 'negativo' }, { texto: ' pagados en intereses', tono: null }] },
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
    expect(await within(cred).findByText('~$420.000')).toBeInTheDocument()
    expect(within(cred).getByRole('tooltip', { hidden: true })).toHaveTextContent(/Estimado por amortización/)
    expect(document.getElementById('pasivos-total')).toHaveTextContent('~$420.000 pagados en intereses')
  })

  it('sin pasivos pinta un solo vacío, sin cifras ni paneles', async () => {
    conResumen({ ...resumenCompleto, total: 0, dato: null, segmentos: [], creditos: [], tarjetas: [], terminadas: [], texto_vacio: { titulo: 'No registraste pasivos', texto: 'Texto del backend' }, texto_cero: 'Estás al día' })
    renderWithProviders(<Pasivos active />)
    expect(await screen.findByText('No registraste pasivos')).toBeInTheDocument()
    expect(document.getElementById('pasivos-total')).not.toHaveTextContent('$')
    expect(screen.queryByText('Estás al día')).toBeNull()
    expect(document.getElementById('pasivos-creditos')).toBeNull()
    expect(document.getElementById('pasivos-tarjetas')).toBeNull()
  })

  it('con total en cero pinta el texto del backend y oculta el panel sin filas', async () => {
    conResumen({ ...resumenCompleto, creditos: [], total: 0, segmentos: [], texto_cero: 'Estás al día' })
    renderWithProviders(<Pasivos active />)
    expect(await screen.findByText('Estás al día')).toBeInTheDocument()
    expect(document.getElementById('pasivos-creditos')).toBeNull()
    expect(document.getElementById('pasivos-tarjetas')).toBeInTheDocument()
  })

  it('la ayuda de intereses de la tarjeta y de la columna se abre al tocar y se cierra con Escape', async () => {
    const user = userEvent.setup()
    conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    const grid = document.getElementById('pasivos-grid-tarjeta') as HTMLElement
    await within(grid).findByText(/Intereses pagados:/)
    abrirAcciones()
    const tip = within(grid).getByRole('tooltip', { hidden: true })
    expect(tip).toHaveTextContent(tarjeta.frases.intereses_ayuda)
    expect(tip).toHaveClass('sr-only')
    await user.click(within(grid).getByRole('button', { name: 'Ayuda' }))
    expect(tip).not.toHaveClass('sr-only')
    await user.keyboard('{Escape}')
    expect(tip).toHaveClass('sr-only')
    expect(within(grid).getByRole('button', { name: 'Editar' })).toHaveAccessibleDescription('Visa Oro')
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
    abrirAcciones()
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
    abrirAcciones()
    await user.click(within(document.getElementById(grid) as HTMLElement).getByRole('button', { name: boton }))
    expect(await within(dialog()).findByRole('button', { name: boton })).toBeInTheDocument()
    expect(dialog()).toHaveTextContent(titulo)
  })

  it('la card de crédito tiene los tres botones de pago y la de tarjeta no tiene Pagar cuota', async () => {
    conResumen()
    renderWithProviders(<Pasivos active />, { estado: full() })
    const credito = await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Crédito carro')
    expect(credito).toBeInTheDocument()
    abrirAcciones()
    const nombres = (id: string) =>
      within(document.getElementById(id) as HTMLElement)
        .getAllByRole('button')
        .map((b) => b.textContent)
        .filter((n) => n !== '' && n !== 'Ayuda')
    expect(nombres('pasivos-grid-credito')).toEqual(['Pagar cuota', 'Abonar', 'Liquidar', 'Editar'])
    expect(nombres('pasivos-grid-tarjeta')).toEqual(['Abonar', 'Liquidar', 'Adelanto', 'Editar'])
  })
})
