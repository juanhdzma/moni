import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest'
import { Intro } from '@/features/intro'
import { estado } from '@/test/factories'
import { mockFetch } from '@/test/mockFetch'
import { precargarMeta, renderWithProviders } from '@/test/render'
import type { Intro as Datos, PasoIntro } from '@/types'

beforeAll(precargarMeta)
afterEach(() => vi.unstubAllGlobals())

const paso = (id: PasoIntro['id']): PasoIntro => ({
  id, etiqueta: id, contador: `Paso ${id}`, titulo: `¿${id}?`, texto: '', boton: `Agregar ${id}`, items: [],
})
const datos = (ids: PasoIntro['id'][]): Datos => ({
  titulo: 'Empecemos', texto: '', atras: 'Atrás', saltar: 'Saltar', siguiente: 'Siguiente', terminar: 'Terminar', cerrar: 'Cerrar intro', pasos: ids.map(paso),
})

const montar = (ids: PasoIntro['id'][], rutas: Record<string, unknown> = {}) => {
  const f = mockFetch({ 'GET /api/intro': datos(ids), ...rutas })
  renderWithProviders(<Intro active />, { estado: estado({ mostrar_intro: true, hoy: '2026-06-15' }) })
  return { f, user: userEvent.setup() }
}

const guardar = async (user: ReturnType<typeof userEvent.setup>) => {
  const boton = await waitFor(() => {
    const b = document.querySelector<HTMLElement>('#modal-overlay button[type="submit"]')
    expect(b).not.toBeNull()
    return b as HTMLElement
  })
  await user.click(boton)
}

describe('Intro: cada paso abre su formulario', () => {
  it.each([
    ['pasivos', '/api/pasivo', 'Nuevo pasivo'],
    ['inversiones', '/api/inv', 'Nueva inversión'],
    ['porCobrar', '/api/cobrar', 'Nuevo préstamo'],
    ['activos', '/api/activo', 'Nuevo bien'],
  ] as const)('%s: lo que ya se tenía se guarda con crear_tx false', async (id, url, titulo) => {
    const { f, user } = montar([id], { [`POST ${url}`]: {} })
    await user.click(await screen.findByRole('button', { name: `Agregar ${id}` }))
    expect(document.getElementById('modal-overlay')).toHaveTextContent(titulo)
    await guardar(user)
    await waitFor(() => expect(f.callsTo('POST', url)).toHaveLength(1))
    expect(f.callsTo('POST', url)[0]?.body).toMatchObject({ crear_tx: false })
  })

  it('recurrentes guarda un recurrente', async () => {
    const { f, user } = montar(['recurrentes'], { 'POST /api/rec': {} })
    await user.click(await screen.findByRole('button', { name: 'Agregar recurrentes' }))
    await guardar(user)
    await waitFor(() => expect(f.callsTo('POST', '/api/rec')).toHaveLength(1))
  })

  it('cartera carga el saldo y lo guarda', async () => {
    const { f, user } = montar(['cartera'], { 'PUT /api/cartera': {} })
    await user.click(await screen.findByRole('button', { name: 'Agregar cartera' }))
    await guardar(user)
    await waitFor(() => expect(f.callsTo('PUT', '/api/cartera')).toHaveLength(1))
  })

  it('Siguiente, Atrás y las pestañas de paso navegan', async () => {
    const { user } = montar(['pasivos', 'inversiones', 'activos'])
    const actual = () => screen.getByRole('heading', { level: 3 }).textContent
    await screen.findByText('¿pasivos?')
    expect(screen.queryByRole('button', { name: 'Atrás' })).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Saltar' }))
    expect(actual()).toBe('¿inversiones?')
    await user.click(screen.getByRole('button', { name: 'Atrás' }))
    expect(actual()).toBe('¿pasivos?')
    await user.click(screen.getByRole('button', { name: 'activos' }))
    expect(actual()).toBe('¿activos?')
    expect(screen.getByRole('button', { name: 'activos' })).toHaveAttribute('aria-current', 'step')
    expect(screen.queryByRole('button', { name: 'Cerrar intro' })).toBeNull()
  })
})
