import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { failure, mockFetch } from '@/test/mockFetch'
import { renderWithProviders } from '@/test/render'
import { Notificaciones } from '@/features/settings/Notificaciones'

const subscription = { endpoint: 'https://fcm.googleapis.com/x', toJSON: () => ({ endpoint: 'https://fcm.googleapis.com/x', keys: { p256dh: 'p', auth: 'a' } }), unsubscribe: vi.fn(() => Promise.resolve(true)) }

function stubPush(existing: unknown = null) {
  const pushManager = { subscribe: vi.fn(() => Promise.resolve(subscription)), getSubscription: vi.fn(() => Promise.resolve(existing)) }
  const reg = { pushManager }
  vi.stubGlobal('PushManager', class {})
  vi.stubGlobal('Notification', { requestPermission: vi.fn(() => Promise.resolve('granted')) })
  Object.defineProperty(navigator, 'serviceWorker', {
    configurable: true,
    value: { register: vi.fn(() => Promise.resolve(reg)), ready: Promise.resolve(reg), getRegistration: vi.fn(() => Promise.resolve(existing ? reg : undefined)) },
  })
  return pushManager
}

beforeEach(() => localStorage.clear())
afterEach(() => {
  vi.unstubAllGlobals()
  Reflect.deleteProperty(navigator, 'serviceWorker')
})

describe('notificaciones', () => {
  it('sin soporte muestra el aviso para iPhone', async () => {
    mockFetch()
    renderWithProviders(<Notificaciones />)
    expect(await screen.findByText(/no soporta notificaciones/)).toBeInTheDocument()
  })

  it('explica como funciona el aviso', async () => {
    stubPush()
    mockFetch()
    renderWithProviders(<Notificaciones />)
    expect(screen.getByText(/Cómo funciona/)).toBeInTheDocument()
    expect(await screen.findByText('Aviso diario a las 8:00 de las cuotas, rendimientos, cobros y recurrentes que vencen hoy o mañana.')).toBeInTheDocument()
  })

  it('probar manda el test', async () => {
    stubPush(subscription)
    const api = mockFetch({ 'POST /api/push/test': { ok: true } })
    renderWithProviders(<Notificaciones />)
    await userEvent.click(await screen.findByRole('button', { name: 'Enviar prueba' }))
    await waitFor(() => expect(api.callsTo('POST', '/api/push/test')).toHaveLength(1))
    expect(await screen.findByText('Notificación enviada')).toBeInTheDocument()
  })

  it('activar pide la clave y manda la suscripcion', async () => {
    const pushManager = stubPush()
    const api = mockFetch({ 'GET /api/push/key': { key: 'AQID' }, 'POST /api/push/subscribe': { ok: true } })
    renderWithProviders(<Notificaciones />)
    await userEvent.click(await screen.findByRole('switch', { name: 'Activar en este dispositivo' }))
    await waitFor(() => expect(api.callsTo('POST', '/api/push/subscribe')).toHaveLength(1))
    expect(pushManager.subscribe).toHaveBeenCalledWith({ userVisibleOnly: true, applicationServerKey: new Uint8Array([1, 2, 3]) })
    const call = api.callsTo('POST', '/api/push/subscribe')[0]
    expect(call?.headers['X-Moni-Request']).toBe('1')
    expect(call?.body).toEqual({ endpoint: subscription.endpoint, keys: { p256dh: 'p', auth: 'a' } })
    await waitFor(() => expect(screen.getByRole('switch')).toBeChecked())
  })

  it('si falla guardar la suscripcion deja el switch apagado y desuscribe', async () => {
    stubPush()
    subscription.unsubscribe.mockClear()
    mockFetch({ 'GET /api/push/key': { key: 'AQID' }, 'POST /api/push/subscribe': failure(500, 'No se pudo guardar') })
    renderWithProviders(<Notificaciones />)
    await userEvent.click(await screen.findByRole('switch'))
    expect(await screen.findByText('No se pudo guardar')).toBeInTheDocument()
    expect(subscription.unsubscribe).toHaveBeenCalledTimes(1)
    expect(screen.getByRole('switch')).not.toBeChecked()
  })

  it('desactivar borra la suscripcion en el backend y en el navegador', async () => {
    stubPush(subscription)
    const api = mockFetch({ 'POST /api/push/unsubscribe': { ok: true } })
    renderWithProviders(<Notificaciones />)
    await waitFor(() => expect(screen.getByRole('switch')).toBeChecked())
    await userEvent.click(screen.getByRole('switch'))
    await waitFor(() => expect(api.callsTo('POST', '/api/push/unsubscribe')[0]?.body).toEqual({ endpoint: subscription.endpoint }))
    expect(subscription.unsubscribe).toHaveBeenCalled()
    await waitFor(() => expect(screen.getByRole('switch')).not.toBeChecked())
  })
})

describe('dispositivos suscritos', () => {
  const otro = { id: 7, titulo: 'Chrome en Mac', detalle: 'Desde 01/11/2026', actual: false, aria_quitar: 'Quitar Chrome en Mac', confirmar_eliminar: '¿Quitar «Chrome en Mac»?' }
  const este = { id: 8, titulo: 'iPhone', detalle: 'Desde 02/11/2026', actual: true, aria_quitar: 'Quitar iPhone', confirmar_eliminar: '¿Quitar «iPhone»?' }

  it('sin suscripciones lo dice, también en navegadores sin soporte', async () => {
    mockFetch()
    renderWithProviders(<Notificaciones />)
    expect(await screen.findByText('Ningún dispositivo está suscrito.')).toBeInTheDocument()
  })

  it('si la lista falla muestra el mensaje del backend', async () => {
    mockFetch({ 'GET /api/push/suscripciones': failure(500, 'No se pudo leer la lista') })
    renderWithProviders(<Notificaciones />)
    expect(await screen.findByText('No se pudo leer la lista')).toBeInTheDocument()
  })

  it('manda el endpoint propio, pide confirmación, borra otro dispositivo y recarga la lista', async () => {
    stubPush(subscription)
    const api = mockFetch({ 'GET /api/push/suscripciones': [este, otro], 'DELETE /api/push/suscripciones/7': new Response(null, { status: 204 }) })
    renderWithProviders(<Notificaciones />)
    await userEvent.click(await screen.findByRole('button', { name: 'Quitar Chrome en Mac' }))
    expect(api.callsTo('GET', '/api/push/suscripciones')[0]?.headers).toEqual({ 'X-Moni-Push-Endpoint': subscription.endpoint })
    expect(screen.getByRole('dialog')).toHaveTextContent(otro.confirmar_eliminar)
    expect(api.mutations()).toHaveLength(0)
    await userEvent.click(screen.getByRole('button', { name: 'Eliminar' }))
    await waitFor(() => expect(api.callsTo('GET', '/api/push/suscripciones')).toHaveLength(2))
    expect(api.mutations().map((c) => `${c.method} ${c.url}`)).toEqual(['DELETE /api/push/suscripciones/7'])
    expect(screen.getByRole('switch')).toBeChecked()
  })

  it('quitar este dispositivo desuscribe el navegador y apaga el switch', async () => {
    stubPush(subscription)
    const api = mockFetch({ 'GET /api/push/suscripciones': [este], 'POST /api/push/unsubscribe': { ok: true } })
    renderWithProviders(<Notificaciones />)
    await waitFor(() => expect(screen.getByRole('switch')).toBeChecked())
    await userEvent.click(await screen.findByRole('button', { name: 'Quitar iPhone' }))
    await userEvent.click(screen.getByRole('button', { name: 'Eliminar' }))
    await waitFor(() => expect(screen.getByRole('switch')).not.toBeChecked())
    expect(api.mutations().map((c) => c.url)).toEqual(['/api/push/unsubscribe'])
    expect(subscription.unsubscribe).toHaveBeenCalled()
  })
})
