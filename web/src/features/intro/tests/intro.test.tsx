import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { Intro } from '@/features/intro'
import { estado } from '@/test/factories'
import { mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { Shell } from '@/shell/layout/Shell'
import type { Intro as Datos, PasoIntro } from '@/types'

const paso = (id: PasoIntro['id'], titulo: string, items: PasoIntro['items'] = []): PasoIntro => ({
  id, etiqueta: titulo, contador: `Paso ${titulo}`, titulo: `¿${titulo}?`, texto: '', boton: `Agregar ${titulo}`, items,
})
const datos: Datos = {
  titulo: 'Empecemos', texto: '', atras: 'Atrás', saltar: 'Saltar', siguiente: 'Siguiente', terminar: 'Terminar', cerrar: 'Cerrar intro',
  pasos: [paso('pasivos', 'Deudas'), paso('activos', 'Posesiones', [{ id: 1, nombre: 'Moto', valor: '$100' }])],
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
    expect(screen.getByText('Moto')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Terminar' }))
    await waitFor(() => expect(f.mutations()).toHaveLength(1))
    expect(f.mutations()[0]).toMatchObject({ method: 'PUT', url: '/api/intro', body: { abierta: false }, headers: { 'X-Moni-Request': '1' } })
  })

  it('al agregar la deja abierta y abre el form sin marcar que es nuevo', async () => {
    const { f, user } = setup()
    await user.click(await screen.findByRole('button', { name: 'Agregar Deudas' }))
    const casilla = await screen.findByRole('checkbox')
    expect(f.mutations()[0]).toMatchObject({ method: 'PUT', url: '/api/intro', body: { abierta: true } })
    expect(casilla).not.toBeChecked()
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
