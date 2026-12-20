import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { conAfectadas, failure, mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { expectLabels, modalBody } from '@/test/labels'
import { estado as estadoBase } from '@/test/factories'
import { META } from '@/test/meta'
import { Settings } from '@/features/settings'

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'], now: new Date(2026, 5, 15, 10, 30) })
})
afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

const OPS = {
  items: [
    { clave: 'pasivo:1:2026-01-01', tipo: 'pasivo', fuente_id: 1, fecha: '2026-01-01', etiqueta: 'Moto', texto: 'Moto · 1 ene 2026' },
    { clave: 'recurrente:2:2026-02-01', tipo: 'recurrente', fuente_id: 2, fecha: '2026-02-01', etiqueta: null, texto: 'Recurrente 2 · 1 feb 2026' },
  ],
  texto_vacio: 'Ninguna operación oculta.',
}

describe('categorias', () => {
  it('agrega con POST /api/categorias y refresca el bootstrap porque el header declara categorias', async () => {
    const base = estadoBase()
    const gasto = [...base.categorias.gasto, { nombre: 'Mascotas', sistema: false }]
    const nuevas = { ...base.categorias, gasto }
    const f = mockFetch({ 'POST /api/categorias': conAfectadas(nuevas, 'categorias'), 'GET /api/bootstrap': { ...base, categorias: nuevas } })
    renderWithProviders(<Settings active />)
    await userEvent.click(await screen.findByRole('radio', { name: 'Gastos' }))
    await userEvent.type(document.getElementById('settings-new-cat-gasto') as HTMLInputElement, 'Mascotas{Enter}')
    expect(await screen.findByText('Mascotas')).toBeInTheDocument()
    expect(f.callsTo('GET', '/api/bootstrap')).toHaveLength(1)
    expect(f.mutations()[0]).toMatchObject({ method: 'POST', url: '/api/categorias', headers: { 'X-Moni-Request': '1' }, body: { tipo: 'gasto', nombre: 'Mascotas' } })
    expect((document.getElementById('settings-new-cat-gasto') as HTMLInputElement).value).toBe('')
  })

  it('quita una custom con DELETE y query', async () => {
    const base = estadoBase()
    const estado = { ...base, categorias: { ...base.categorias, gasto: [...base.categorias.gasto, { nombre: 'Mascotas', sistema: false, aria_eliminar: 'Eliminar Mascotas', confirmar_eliminar: '¿Eliminar la categoría «Mascotas»?' }] } }
    const f = mockFetch({ 'DELETE /api/categorias': conAfectadas(base.categorias, 'categorias'), 'GET /api/bootstrap': base })
    renderWithProviders(<Settings active />, { estado })
    await userEvent.click(await screen.findByRole('radio', { name: 'Gastos' }))
    await userEvent.click(screen.getByRole('button', { name: 'Eliminar Mascotas' }))
    expect(screen.getByRole('dialog')).toHaveTextContent('¿Eliminar la categoría «Mascotas»?')
    await userEvent.click(screen.getByRole('button', { name: 'Cancelar' }))
    expect(f.mutations()).toHaveLength(0)
    await userEvent.click(screen.getByRole('button', { name: 'Eliminar Mascotas' }))
    await userEvent.click(screen.getByRole('button', { name: 'Eliminar' }))
    await waitFor(() => expect(screen.queryByText('Mascotas')).toBeNull())
    expect(f.mutations()[0]).toMatchObject({ method: 'DELETE', url: '/api/categorias?tipo=gasto&nombre=Mascotas', headers: { 'X-Moni-Request': '1' } })
  })

  it('las categorias de sistema no tienen boton de eliminar', async () => {
    mockFetch()
    renderWithProviders(<Settings active />)
    expect(await screen.findByText('Intereses')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Eliminar Intereses' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Eliminar Pago pasivo' })).toBeNull()
  })
})

describe('indice', () => {
  it('lleva a la seccion al tocar su chip', async () => {
    mockFetch({})
    const scroll = vi.fn()
    Element.prototype.scrollIntoView = scroll
    renderWithProviders(<Settings active />)
    await userEvent.click(screen.getByRole('button', { name: 'Seguridad' }))
    expect(scroll.mock.contexts[0]).toBe(document.getElementById('settings-seguridad-card'))
    Reflect.deleteProperty(Element.prototype, 'scrollIntoView')
  })
})

describe('operaciones ocultas', () => {
  it('lista lo que devuelve el backend y restaura una', async () => {
    const f = mockFetch({ 'GET /api/ops-ocultas': OPS, 'DELETE /api/ops-ocultas': {} })
    renderWithProviders(<Settings active />)
    expect(await screen.findByText('Moto · 1 ene 2026')).toBeInTheDocument()
    expect(screen.queryByText('pasivo:1:2026-01-01')).toBeNull()
    await userEvent.click(screen.getAllByRole('button', { name: 'Restaurar' })[0] as HTMLElement)
    await waitFor(() => expect(screen.queryByText('Mascotas')).toBeNull())
    expect(f.mutations()[0]).toMatchObject({ method: 'DELETE', url: '/api/ops-ocultas?clave=pasivo%3A1%3A2026-01-01', headers: { 'X-Moni-Request': '1' } })
    await waitFor(() => expect(f.callsTo('GET', '/api/ops-ocultas').length).toBeGreaterThan(1))
  })

  it('restaurar todas manda DELETE sin clave', async () => {
    const f = mockFetch({ 'GET /api/ops-ocultas': OPS, 'DELETE /api/ops-ocultas': {} })
    renderWithProviders(<Settings active />)
    await userEvent.click(await screen.findByRole('button', { name: 'Restaurar todas' }))
    await waitFor(() => expect(screen.queryByText('Mascotas')).toBeNull())
    expect(f.mutations()[0]).toMatchObject({ method: 'DELETE', url: '/api/ops-ocultas', headers: { 'X-Moni-Request': '1' } })
  })

  it('sin ocultas muestra el vacio', async () => {
    mockFetch({ 'GET /api/ops-ocultas': { items: [], texto_vacio: 'Ninguna operación oculta.' } })
    renderWithProviders(<Settings active />)
    expect(await screen.findByText('Ninguna operación oculta.')).toBeInTheDocument()
  })
})

describe('zona de peligro', () => {
  it('muestra el texto y exige la palabra de meta.truncate antes de pedir la clave', async () => {
    const f = mockFetch({ 'POST /api/truncate': { ok: true } })
    renderWithProviders(<Settings active />)
    const card = document.getElementById('settings-danger-card') as HTMLElement
    await waitFor(() => expect(card).toHaveTextContent(META.textos.peligro.nota))
    expect(card.textContent).not.toMatch(/Borra Esto borra/)
    await userEvent.click(screen.getByRole('button', { name: 'Borrar todos los datos' }))
    await userEvent.click(screen.getByRole('button', { name: 'Borrar todo' }))
    expect(screen.getByText('Escribe BORRAR (en mayúsculas) para confirmar')).toBeInTheDocument()
    await userEvent.type(screen.getByPlaceholderText('BORRAR'), 'borrar')
    await userEvent.type(screen.getByLabelText('Clave'), 'secreta')
    await userEvent.click(screen.getByRole('button', { name: 'Borrar todo' }))
    expect(f.mutations()).toHaveLength(0)
  })

  it('con la palabra y la clave envia POST /api/truncate con la clave y recarga', async () => {
    const f = mockFetch({ 'POST /api/truncate': { ok: true } })
    renderWithProviders(<Settings active />)
    await userEvent.click(await screen.findByRole('button', { name: 'Borrar todos los datos' }))
    expect(modalBody()).toHaveTextContent(META.textos.peligro.descripcion_confirmar)
    await userEvent.type(screen.getByPlaceholderText('BORRAR'), ' BORRAR ')
    await userEvent.type(screen.getByLabelText('Clave'), 'secreta{Enter}')
    await waitFor(() => expect(screen.queryByPlaceholderText('BORRAR')).toBeNull())
    expect(f.mutations()).toHaveLength(1)
    expect(f.mutations()[0]).toMatchObject({ method: 'POST', url: '/api/truncate', headers: { 'X-Moni-Request': '1' }, body: { clave: 'secreta' } })
    expect(f.callsTo('GET', '/api/bootstrap').length).toBeGreaterThan(0)
  })

  it('un 403 de clave se muestra en el modal sin cerrarlo', async () => {
    mockFetch({ 'POST /api/truncate': failure(403, 'Ingresa tu clave para confirmar esta acción') })
    renderWithProviders(<Settings active />)
    await userEvent.click(await screen.findByRole('button', { name: 'Borrar todos los datos' }))
    await userEvent.type(screen.getByPlaceholderText('BORRAR'), 'BORRAR')
    await userEvent.type(screen.getByLabelText('Clave'), 'mala{Enter}')
    expect(await screen.findByRole('alert')).toHaveTextContent('Ingresa tu clave para confirmar esta acción')
    expect(screen.getByPlaceholderText('BORRAR')).toBeInTheDocument()
  })
})

describe('teclado', () => {
  it('todo lo accionable es button/input alcanzable por Tab', async () => {
    mockFetch({ 'GET /api/ops-ocultas': OPS })
    renderWithProviders(<Settings active />)
    await screen.findByText('Moto · 1 ene 2026')
    const first = document.getElementById('settings-new-cat-ingreso') as HTMLInputElement
    first.focus()
    await userEvent.tab()
    expect(document.activeElement?.textContent).toBe('Agregar')
    await userEvent.keyboard('{Enter}')
    for (const b of screen.getAllByRole('button')) expect(b.tabIndex).not.toBe(-1)
  })
})

describe('labels', () => {
  it('la confirmación de borrado se encuentra por su label', async () => {
    mockFetch()
    renderWithProviders(<Settings active />)
    await userEvent.click(await screen.findByRole('button', { name: 'Borrar todos los datos' }))
    expectLabels(modalBody(), { 'Escribe BORRAR para confirmar': 'm-confirm-truncate', Clave: 'm-clave' })
  })
})
