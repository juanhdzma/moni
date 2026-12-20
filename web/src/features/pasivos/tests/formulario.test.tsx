import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { estado } from '@/test/factories'
import { failure, invalido, mockFetch } from '@/test/mockFetch'
import { casillaRegistro, dialog } from '@/test/ui'
import { renderWithProviders } from '@/test/render'
import { expectLabels, modalBody } from '@/test/labels'
import { Pasivos } from '@/features/pasivos/index'
import { conResumen, full, hdr, resumenCompleto, tarjeta, installFakeDate } from './fixtures'

installFakeDate()

describe('forms', () => {
  it('crear crédito con crear_tx', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo': {} })
    renderWithProviders(<Pasivos active />)
    await user.click(screen.getByText('Nuevo pasivo'))
    await user.type(document.getElementById('m-nombre') as HTMLElement, '  Libre  ')
    await user.type(document.getElementById('m-monto-ini') as HTMLElement, '2000000')
    await user.type(document.getElementById('m-saldo') as HTMLElement, '1500000')
    await user.type(document.getElementById('m-tasa') as HTMLElement, '24.5')
    await user.type(document.getElementById('m-cuota') as HTMLElement, '100000')
    await user.type(document.getElementById('m-dia-cuota') as HTMLElement, '15')
    await user.click(screen.getByText('Agregar pasivo'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'POST', url: '/api/pasivo', headers: hdr })
    expect(f.mutations()[0]?.body).toEqual({
      nombre: 'Libre',
      monto_inicial: 2000000,
      saldo_actual: 1500000,
      tasa_ea: 24.5,
      cuota_mensual: 100000,
      fecha_inicio: '',
      dia_cuota: 15,
      clase_pasivo: 'prestamo',
      tasa_tipo: 'ea',
      crear_tx: true,
    })
    await waitFor(() => expect(f.callsTo('GET', '/api/pasivos/resumen').length).toBeGreaterThan(1))
  })

  it('crear crédito con crear_tx desactivado', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo': {} })
    renderWithProviders(<Pasivos active />)
    await user.click(screen.getByText('Nuevo pasivo'))
    await user.type(document.getElementById('m-nombre') as HTMLElement, 'X')
    await user.type(document.getElementById('m-saldo') as HTMLElement, '100')
    await user.click(casillaRegistro()!)
    await user.click(screen.getByText('Agregar pasivo'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]?.body).toMatchObject({ crear_tx: false })
  })

  it('crear tarjeta', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo': {} })
    renderWithProviders(<Pasivos active />)
    await user.click(screen.getByText('Nuevo pasivo'))
    await user.click(screen.getByRole('button', { name: 'Tarjeta' }))
    expect(screen.getByText('Pasivo actual (COP)')).toBeInTheDocument()
    await user.type(document.getElementById('m-nombre') as HTMLElement, 'Visa')
    await user.type(document.getElementById('m-cupo') as HTMLElement, '3000000')
    await user.click(screen.getByText('Agregar pasivo'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'POST', url: '/api/pasivo', headers: hdr })
    expect(f.mutations()[0]?.body).toEqual({ nombre: 'Visa', fecha_inicio: '', clase_pasivo: 'tarjeta', cupo: 3000000, franquicia: 'Visa', tasa_tipo: 'ea', crear_tx: true })
  })

  it('no valida reglas de negocio: manda el payload y muestra el 422 del backend', async () => {
    const user = userEvent.setup()
    const f = mockFetch({ 'POST /api/pasivo': invalido('Saldo requerido') })
    renderWithProviders(<Pasivos active />)
    await user.click(screen.getByText('Nuevo pasivo'))
    await user.type(document.getElementById('m-nombre') as HTMLElement, 'X')
    await user.click(screen.getByText('Agregar pasivo'))
    await waitFor(() => expect(document.getElementById('m-status')).toHaveTextContent('Saldo requerido'))
    expect(document.getElementById('m-status')).toHaveClass('err')
    expect(f.mutations()).toHaveLength(1)
    expect(f.mutations()[0]?.body).toMatchObject({ nombre: 'X', clase_pasivo: 'prestamo' })
    expect(f.mutations()[0]?.body).not.toHaveProperty('saldo_actual')
    expect(f.mutations()[0]?.body).not.toHaveProperty('es_tarjeta')
  })

  it('error del backend se muestra en el modal', async () => {
    const user = userEvent.setup()
    mockFetch({ 'POST /api/pasivo': invalido('boom') })
    renderWithProviders(<Pasivos active />)
    await user.click(screen.getByText('Nuevo pasivo'))
    await user.type(document.getElementById('m-nombre') as HTMLElement, 'X')
    await user.type(document.getElementById('m-saldo') as HTMLElement, '5')
    await user.click(screen.getByText('Agregar pasivo'))
    await waitFor(() => expect(document.getElementById('m-status')).toHaveTextContent('boom'))
    expect(document.getElementById('m-status')).toHaveClass('err')
  })

  it('editar: PUT sin crear_tx ni id en el body', async () => {
    const user = userEvent.setup()
    const f = conResumen(resumenCompleto, { 'PUT /api/pasivo/1': {} })
    renderWithProviders(<Pasivos active />, { estado: full() })
    await user.click(await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Editar'))
    expect(f.callsTo('GET', '/api/pasivo/1')).toHaveLength(1)
    expect(document.getElementById('m-nombre')).toHaveValue('Crédito carro')
    expect(document.getElementById('m-saldo')).toHaveValue('6.000.000')
    expect(casillaRegistro()).toBeNull()
    await user.click(screen.getByText('Guardar cambios'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    const m = f.mutations()[0]
    expect(m).toMatchObject({ method: 'PUT', url: '/api/pasivo/1', headers: hdr })
    expect(m?.body).toEqual({
      nombre: 'Crédito carro',
      monto_inicial: 10000000,
      saldo_actual: 6000000,
      tasa_ea: 20,
      cuota_mensual: 500000,
      fecha_inicio: '',
      dia_cuota: 5,
      clase_pasivo: 'prestamo',
      cupo: 0,
      tasa_tipo: 'ea',
    })
    expect(m?.body).not.toHaveProperty('crear_tx')
    expect(m?.body).not.toHaveProperty('id')
  })

  it.each([
    ['0', 0],
    ['15.5', 15.5],
    ['15,5', '15,5'],
    ['quince', 'quince'],
  ])('el día de pago "%s" llega tal cual al backend y se muestra su 422', async (escrito, enviado) => {
    const user = userEvent.setup()
    const f = conResumen(resumenCompleto, { 'PUT /api/pasivo/1': invalido('Día de pago: no es válido') })
    renderWithProviders(<Pasivos active />, { estado: full() })
    await user.click(await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Editar'))
    const dia = document.getElementById('m-dia-cuota') as HTMLElement
    await user.clear(dia)
    await user.type(dia, escrito)
    await user.click(screen.getByText('Guardar cambios'))
    await waitFor(() => expect(document.getElementById('m-status')).toHaveTextContent('Día de pago: no es válido'))
    expect(f.mutations()[0]?.body).toMatchObject({ dia_cuota: enviado })
    expect(dia).toHaveValue(escrito)
  })

  it('editar con campos borrados los omite para conservar lo guardado y manda dia_cuota null', async () => {
    const user = userEvent.setup()
    const f = conResumen(resumenCompleto, { 'PUT /api/pasivo/1': {} })
    renderWithProviders(<Pasivos active />, { estado: full() })
    await user.click(await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Editar'))
    for (const id of ['m-saldo', 'm-cuota', 'm-monto-ini', 'm-tasa', 'm-dia-cuota']) await user.clear(document.getElementById(id) as HTMLElement)
    await user.click(screen.getByText('Guardar cambios'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]?.body).toEqual({ nombre: 'Crédito carro', fecha_inicio: '', dia_cuota: null, clase_pasivo: 'prestamo', cupo: 0, tasa_tipo: 'ea' })
  })

  it('editar una tarjeta con saldo a favor y sin franquicia conserva ambos', async () => {
    const user = userEvent.setup()
    const favor = { ...tarjeta, saldo_actual: -5000, franquicia: '' as const }
    const f = conResumen({ ...resumenCompleto, tarjetas: [favor] }, { 'PUT /api/pasivo/2': {} })
    renderWithProviders(<Pasivos active />, { estado: estado({ pasivos: [favor] }) })
    await user.click(await within(document.getElementById('pasivos-grid-tarjeta') as HTMLElement).findByText('Editar'))
    const saldo = document.getElementById('m-saldo') as HTMLInputElement
    expect(saldo).toHaveValue('-5.000')
    expect(saldo).toHaveAttribute('inputmode', 'text')
    await user.clear(saldo)
    await user.type(saldo, '-12000')
    expect(saldo).toHaveValue('-12.000')
    await user.click(screen.getByText('Guardar cambios'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]?.body).toMatchObject({ saldo_actual: -12000, franquicia: '' })
    expect(f.mutations()[0]?.body).not.toHaveProperty('dia_cuota')
  })

  it('eliminar: confirm y DELETE', async () => {
    const user = userEvent.setup()
    const f = conResumen(resumenCompleto, { 'DELETE /api/pasivo/1': {} })
    renderWithProviders(<Pasivos active />, { estado: full() })
    await user.click(await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Editar'))
    await user.click(screen.getByRole('button', { name: 'Eliminar' }))
    expect(screen.getByRole('dialog')).toHaveTextContent('¿Eliminar "Crédito carro"?')
    await user.click(screen.getByRole('button', { name: 'Eliminar' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'DELETE', url: '/api/pasivo/1', headers: { 'X-Moni-Request': '1' } })
  })

  it('eliminar: sin confirmar no envía; error va al banner', async () => {
    const user = userEvent.setup()
    const f = conResumen(resumenCompleto, { 'DELETE /api/pasivo/1': failure(500, 'nope') })
    renderWithProviders(<Pasivos active />, { estado: full() })
    const editar = async () => user.click(await within(document.getElementById('pasivos-grid-credito') as HTMLElement).findByText('Editar'))
    await editar()
    await user.click(screen.getByRole('button', { name: 'Eliminar' }))
    await user.click(screen.getByRole('button', { name: 'Cancelar' }))
    expect(f.mutations()).toHaveLength(0)
    await editar()
    await user.click(screen.getByRole('button', { name: 'Eliminar' }))
    await user.click(screen.getByRole('button', { name: 'Eliminar' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    await waitFor(() => expect(f.callsTo('GET', '/api/pasivos/resumen').length).toBeGreaterThan(1))
  })
  it('ofrece tasa MV: muestra la equivalencia y manda el tipo de tasa elegido', async () => {
    const user = userEvent.setup()
    const f = conResumen(resumenCompleto, {
      'POST /api/pasivo': {},
      'GET /api/calc/tasa': { texto: 'Equivale a 289,60% EA' },
    })
    renderWithProviders(<Pasivos active />)
    await user.click(screen.getByText('Nuevo pasivo'))
    await user.type(document.getElementById('m-nombre') as HTMLElement, 'Libre')
    await user.type(document.getElementById('m-saldo') as HTMLElement, '100')
    await user.type(document.getElementById('m-tasa') as HTMLElement, '2')
    await user.click(within(dialog()).getByRole('button', { name: 'MV' }))
    await waitFor(() => expect(document.getElementById('tasa-equiv')).toHaveTextContent('Equivale a 289,60% EA'))
    expect(f.callsTo('GET', '/api/calc/tasa?valor=2&tipo=mv')).toHaveLength(1)
    await user.click(screen.getByText('Agregar pasivo'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]?.body).toMatchObject({ tasa_ea: 2, tasa_tipo: 'mv' })
  })

  it('con la tasa en EA manda tasa_tipo ea', async () => {
    const user = userEvent.setup()
    const f = conResumen(resumenCompleto, { 'POST /api/pasivo': {} })
    renderWithProviders(<Pasivos active />)
    await user.click(screen.getByText('Nuevo pasivo'))
    await user.type(document.getElementById('m-saldo') as HTMLElement, '100')
    await user.type(document.getElementById('m-tasa') as HTMLElement, '24')
    await user.click(screen.getByText('Agregar pasivo'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]?.body).toMatchObject({ tasa_tipo: 'ea' })
  })

  it.each(['', '0'])('con MV elegido y la tasa en "%s" manda el tipo de tasa elegido', async (tasa) => {
    const user = userEvent.setup()
    const f = conResumen(resumenCompleto, { 'POST /api/pasivo': {} })
    renderWithProviders(<Pasivos active />)
    await user.click(screen.getByText('Nuevo pasivo'))
    await user.type(document.getElementById('m-saldo') as HTMLElement, '100')
    if (tasa) await user.type(document.getElementById('m-tasa') as HTMLElement, tasa)
    await user.click(within(dialog()).getByRole('button', { name: 'MV' }))
    await user.click(screen.getByText('Agregar pasivo'))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]?.body).toMatchObject({ tasa_tipo: 'mv' })
  })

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
})
