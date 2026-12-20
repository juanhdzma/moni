import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { Intro } from '@/features/intro'
import { estado } from '@/test/factories'
import { conAfectadas, mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { Shell } from '@/shell/layout/Shell'
import type { Intro as Datos, PasoIntro } from '@/types'

const paso = (id: PasoIntro['id'], titulo: string, items: PasoIntro['items'] = []): PasoIntro => ({
  id, etiqueta: titulo, contador: `Paso ${titulo}`, titulo: `¿${titulo}?`, texto: '', boton: `Agregar ${titulo}`, items, hecho: items.length > 0, boton_avance: items.length ? 'Siguiente' : 'Saltar',
})
const datos: Datos = {
  titulo: 'Empecemos', texto: '', atras: 'Atrás', saltar: 'Saltar', siguiente: 'Siguiente', terminar: 'Terminar', cerrar: 'Cerrar intro',
  pasos: [paso('pasivos', 'Pasivos'), paso('porCobrar', 'Te deben'), paso('activos', 'Bienes', [{ id: 1, nombre: 'Moto', valor: '$100' }])],
}
const setup = () => {
  const f = mockFetch({ 'GET /api/intro': datos, 'PUT /api/intro': { mostrar: true } })
  renderWithProviders(<Intro active />, { estado: estado({ mostrar_intro: true }) })
  return { f, user: userEvent.setup() }
}

describe('Intro', () => {
  it('recorre los pasos y termina guardando que se cerró', async () => {
    const { f, user } = setup()
    await user.click(await screen.findByRole('button', { name: 'Saltar' }))
    await user.click(screen.getByRole('button', { name: 'Saltar' }))
    expect(screen.getByText('Moto')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Terminar' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'PUT', url: '/api/intro', body: { abierta: false }, headers: { 'X-Moni-Request': '1' } })
  })

  it('el texto del botón de avance viene del paso, no de si tiene items', async () => {
    mockFetch({ 'GET /api/intro': { ...datos, pasos: [{ ...paso('pasivos', 'Pasivos', [{ id: 1, nombre: 'Moto', valor: '$1' }]), boton_avance: 'Continuar' }, paso('activos', 'Bienes')] } })
    renderWithProviders(<Intro active />, { estado: estado({ mostrar_intro: true }) })
    expect(await screen.findByRole('button', { name: 'Continuar' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Siguiente' })).toBeNull()
  })

  it('al agregar abre el form sin marcar que es nuevo y no toca el estado de la intro', async () => {
    const { f, user } = setup()
    await user.click(await screen.findByRole('button', { name: 'Agregar Pasivos' }))
    expect(await screen.findByRole('checkbox')).not.toBeChecked()
    expect(f.mutations()).toHaveLength(0)
  })

  it('la llave porCobrar abre el form de préstamos por cobrar', async () => {
    const { user } = setup()
    await user.click(await screen.findByRole('button', { name: 'Saltar' }))
    await user.click(screen.getByRole('button', { name: 'Agregar Te deben' }))
    expect(await screen.findByLabelText('Monto prestado (COP)')).toBeInTheDocument()
  })

  it('cerrarla solo recarga el bootstrap y quita la pestaña', async () => {
    const f = mockFetch({ 'GET /api/intro': datos, 'PUT /api/intro': conAfectadas({ mostrar: false }, 'intro'), 'GET /api/bootstrap': estado() })
    renderWithProviders(<Shell />, { estado: estado({ mostrar_intro: true }) })
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Cerrar intro' }))
    await waitFor(() => expect(screen.queryByRole('button', { name: 'Inicio' })).toBeNull())
    expect(screen.getByRole('button', { name: 'Dashboard', current: 'page' })).toBeInTheDocument()
    const despues = f.calls.slice(f.calls.findIndex((c) => c.method === 'PUT') + 1).map((c) => c.url)
    expect(despues.filter((u) => u === '/api/bootstrap')).toHaveLength(1)
    expect(f.callsTo('GET', '/api/intro')).toHaveLength(1)
  })

  it('al borrar todos los datos salta de Ajustes a Inicio', async () => {
    mockFetch({ 'GET /api/intro': datos, 'POST /api/truncate': { ok: true }, 'GET /api/bootstrap': estado({ mostrar_intro: true }) })
    renderWithProviders(<Shell />, { estado: estado() })
    const user = userEvent.setup()
    await user.click(screen.getByRole('button', { name: 'Ajustes' }))
    await user.click(await screen.findByRole('button', { name: 'Borrar todos los datos' }))
    await user.type(await screen.findByPlaceholderText('BORRAR'), 'BORRAR')
    await user.type(screen.getByLabelText('Clave'), 'secreta{Enter}')
    expect(await screen.findByRole('button', { name: 'Inicio', current: 'page' })).toBeInTheDocument()
  })

  it('la pestaña Inicio abre por defecto solo si el backend la pide', async () => {
    mockFetch({ 'GET /api/intro': datos })
    const { unmount } = renderWithProviders(<Shell />, { estado: estado({ mostrar_intro: true }) })
    expect(await screen.findByRole('button', { name: 'Inicio', current: 'page' })).toBeInTheDocument()
    unmount()
    renderWithProviders(<Shell />, { estado: estado() })
    expect(screen.queryByRole('button', { name: 'Inicio' })).toBeNull()
  })
})
