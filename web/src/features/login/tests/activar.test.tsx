import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import * as webauthn from '@simplewebauthn/browser'
import App from '@/app/App'
import { ActivarDispositivo } from '@/features/login/ActivarDispositivo'
import { failure, mockFetch } from '@/test/mockFetch'
import { ESTADO_AUTENTICADO, renderWithProviders } from '@/test/render'

vi.mock('@simplewebauthn/browser', () => ({
  browserSupportsWebAuthn: vi.fn(() => true),
  platformAuthenticatorIsAvailable: vi.fn(() => Promise.resolve(true)),
  startAuthentication: vi.fn(),
  startRegistration: vi.fn(),
}))

beforeEach(() => {
  vi.clearAllMocks()
  localStorage.clear()
  vi.mocked(webauthn.browserSupportsWebAuthn).mockReturnValue(true)
  vi.mocked(webauthn.platformAuthenticatorIsAvailable).mockResolvedValue(true)
})
afterEach(() => {
  vi.unstubAllGlobals()
  Reflect.deleteProperty(navigator, 'serviceWorker')
})

function stubPush(permission = 'default', actual: unknown = null, fallo?: Error) {
  const sub = { endpoint: 'https://fcm.googleapis.com/x', toJSON: () => ({ endpoint: 'https://fcm.googleapis.com/x' }) }
  const reg = { pushManager: { subscribe: () => (fallo ? Promise.reject(fallo) : Promise.resolve(sub)), getSubscription: () => Promise.resolve(actual) } }
  vi.stubGlobal('PushManager', class {})
  vi.stubGlobal('Notification', { permission, requestPermission: () => Promise.resolve('granted') })
  Object.defineProperty(navigator, 'serviceWorker', {
    configurable: true,
    value: { register: () => Promise.resolve(reg), ready: Promise.resolve(reg), getRegistration: () => Promise.resolve(reg) },
  })
}

describe('activar en el dispositivo', () => {
  const dialogo = () => screen.queryByRole('dialog', { name: 'Activar en este dispositivo' })

  it('al abrir la app con sesion ofrece la passkey y la registra con el nombre del dispositivo', async () => {
    const opciones = { challenge: 'r', user: { id: 'u' } }
    const credencial = { id: 'nuevo', rawId: 'nuevo', type: 'public-key', response: {}, clientExtensionResults: {} }
    vi.mocked(webauthn.startRegistration).mockResolvedValue(credencial as unknown as Awaited<ReturnType<typeof webauthn.startRegistration>>)
    const m = mockFetch({
      'GET /api/auth/estado': ESTADO_AUTENTICADO,
      'POST /api/auth/passkey/registro/opciones': opciones,
      'POST /api/auth/passkey/registro/verificar': { ok: true, id: 7 },
    })
    const user = userEvent.setup()
    render(<App />)
    const boton = await screen.findByRole('button', { name: 'Activar passkey' })
    expect(boton).toBeDisabled()
    await user.type(screen.getByLabelText('Clave para confirmar'), 'secreta')
    await user.click(boton)
    await waitFor(() => expect(m.callsTo('POST', '/api/auth/passkey/registro/verificar')).toHaveLength(1))
    expect(m.callsTo('POST', '/api/auth/passkey/registro/opciones')[0]?.body).toEqual({ clave: 'secreta' })
    expect(webauthn.startRegistration).toHaveBeenCalledWith({ optionsJSON: opciones })
    expect(m.callsTo('POST', '/api/auth/passkey/registro/verificar')[0]?.body).toEqual({ ...credencial, nombre: 'Este dispositivo' })
    await waitFor(() => expect(dialogo()).toBeNull())
    expect(localStorage.getItem('moni_faceid_dispositivo')).toBe('1')
    expect(localStorage.getItem('moni_faceid_oferta')).toBe('1')
  })

  it('un doble clic en Activar passkey pide el registro una sola vez', async () => {
    vi.mocked(webauthn.startRegistration).mockReturnValue(new Promise(() => undefined))
    const m = mockFetch({ 'GET /api/auth/estado': ESTADO_AUTENTICADO, 'POST /api/auth/passkey/registro/opciones': { challenge: 'r', user: { id: 'u' } } })
    const user = userEvent.setup()
    render(<App />)
    await user.type(await screen.findByLabelText('Clave para confirmar'), 'secreta')
    const boton = screen.getByRole('button', { name: 'Activar passkey' })
    await waitFor(() => expect(boton).toBeEnabled())
    await user.dblClick(boton)
    expect(boton).toBeDisabled()
    expect(m.callsTo('POST', '/api/auth/passkey/registro/opciones')).toHaveLength(1)
  })

  it('un doble clic en Activar notificaciones suscribe una sola vez', async () => {
    localStorage.setItem('moni_faceid_dispositivo', '1')
    stubPush()
    const m = mockFetch({ 'GET /api/push/key': () => new Response(new ReadableStream()) })
    const user = userEvent.setup()
    renderWithProviders(<ActivarDispositivo />)
    const boton = await screen.findByRole('button', { name: 'Activar notificaciones' })
    await user.dblClick(boton)
    expect(boton).toBeDisabled()
    await waitFor(() => expect(m.callsTo('GET', '/api/push/key')).not.toHaveLength(0))
    expect(m.callsTo('GET', '/api/push/key')).toHaveLength(1)
  })

  it('cancelar el prompt no muestra error y deja el aviso, con el foco en el campo de clave', async () => {
    vi.mocked(webauthn.startRegistration).mockRejectedValue(Object.assign(new Error('x'), { name: 'NotAllowedError' }))
    mockFetch({ 'GET /api/auth/estado': ESTADO_AUTENTICADO, 'POST /api/auth/passkey/registro/opciones': { challenge: 'r', user: { id: 'u' } } })
    const user = userEvent.setup()
    render(<App />)
    const activar = await screen.findByRole('button', { name: 'Activar passkey' })
    const clave = screen.getByLabelText('Clave para confirmar')
    await waitFor(() => expect(clave).toHaveFocus())
    await user.type(clave, 'secreta')
    await user.click(activar)
    await waitFor(() => expect(activar).toBeEnabled())
    expect(screen.queryByRole('alert')).toBeNull()
    await user.keyboard('{Escape}')
    expect(dialogo()).toBeNull()
  })

  it('si no se puede revisar qué falta activar, lo avisa en el banner y no usa la consola', async () => {
    const consola = vi.spyOn(console, 'error').mockImplementation(() => undefined)
    vi.mocked(webauthn.platformAuthenticatorIsAvailable).mockResolvedValue(false)
    stubPush()
    Object.defineProperty(navigator, 'serviceWorker', {
      configurable: true,
      value: { getRegistration: () => Promise.resolve({ pushManager: { getSubscription: () => Promise.reject(new Error('x')) } }) },
    })
    mockFetch({ 'GET /api/auth/estado': ESTADO_AUTENTICADO })
    render(<App />)
    await waitFor(() => expect(document.getElementById('err-banner')).toHaveTextContent('No se pudieron revisar las notificaciones en este navegador'))
    expect(dialogo()).toBeNull()
    expect(consola).not.toHaveBeenCalled()
    consola.mockRestore()
  })

  it('una clave incorrecta (403) muestra el mensaje del backend y deja el aviso', async () => {
    mockFetch({ 'GET /api/auth/estado': ESTADO_AUTENTICADO, 'POST /api/auth/passkey/registro/opciones': failure(403, 'Ingresa tu clave para confirmar esta acción') })
    const user = userEvent.setup()
    render(<App />)
    await user.type(await screen.findByLabelText('Clave para confirmar'), 'mala')
    await user.click(screen.getByRole('button', { name: 'Activar passkey' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Ingresa tu clave para confirmar esta acción')
    expect(dialogo()).not.toBeNull()
  })

  it('un 409 al registrar muestra el mensaje del backend', async () => {
    mockFetch({ 'GET /api/auth/estado': ESTADO_AUTENTICADO, 'POST /api/auth/passkey/registro/opciones': failure(409, 'Límite de passkeys alcanzado') })
    const user = userEvent.setup()
    render(<App />)
    await user.type(await screen.findByLabelText('Clave para confirmar'), 'secreta')
    await user.click(screen.getByRole('button', { name: 'Activar passkey' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Límite de passkeys alcanzado')
  })

  it('Tab no sale del diálogo y Escape lo cierra aunque el foco esté fuera', async () => {
    mockFetch({ 'GET /api/auth/estado': ESTADO_AUTENTICADO })
    const user = userEvent.setup()
    render(<App />)
    const clave = await screen.findByLabelText('Clave para confirmar')
    const ahoraNo = screen.getByRole('button', { name: 'Ahora no' })
    ahoraNo.focus()
    await user.tab()
    expect(clave).toHaveFocus()
    await user.tab({ shift: true })
    expect(ahoraNo).toHaveFocus()
    document.body.focus()
    await user.keyboard('{Escape}')
    expect(dialogo()).toBeNull()
  })

  it('Ahora no lo cierra sin pedir nada', async () => {
    const m = mockFetch({ 'GET /api/auth/estado': ESTADO_AUTENTICADO })
    const user = userEvent.setup()
    render(<App />)
    await user.click(await screen.findByRole('button', { name: 'Ahora no' }))
    expect(dialogo()).toBeNull()
    expect(m.callsTo('POST', '/api/auth/passkey/registro/opciones')).toHaveLength(0)
  })

  it('no vuelve a aparecer si ya se le pregunto antes', () => {
    localStorage.setItem('moni_faceid_oferta', '1')
    mockFetch()
    renderWithProviders(<ActivarDispositivo />)
    expect(webauthn.platformAuthenticatorIsAvailable).not.toHaveBeenCalled()
    expect(dialogo()).toBeNull()
  })

  it('si el dispositivo ya tiene passkey solo ofrece las notificaciones', async () => {
    localStorage.setItem('moni_faceid_dispositivo', '1')
    stubPush()
    mockFetch()
    renderWithProviders(<ActivarDispositivo />)
    expect(await screen.findByRole('button', { name: 'Activar notificaciones' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Activar passkey' })).toBeNull()
  })

  it('activar notificaciones suscribe el dispositivo y cierra el aviso', async () => {
    localStorage.setItem('moni_faceid_dispositivo', '1')
    stubPush()
    const m = mockFetch({ 'GET /api/push/key': { key: 'AQID' }, 'POST /api/push/subscribe': { ok: true } })
    renderWithProviders(<ActivarDispositivo />)
    await userEvent.click(await screen.findByRole('button', { name: 'Activar notificaciones' }))
    await waitFor(() => expect(dialogo()).toBeNull())
    expect(m.callsTo('POST', '/api/push/subscribe')).toHaveLength(1)
  })

  it('activar una opción deja pendiente la otra', async () => {
    stubPush()
    mockFetch({ 'GET /api/push/key': { key: 'AQID' }, 'POST /api/push/subscribe': { ok: true } })
    renderWithProviders(<ActivarDispositivo />)
    await userEvent.click(await screen.findByRole('button', { name: 'Activar notificaciones' }))
    await waitFor(() => expect(screen.queryByRole('button', { name: 'Activar notificaciones' })).toBeNull())
    expect(screen.getByRole('button', { name: 'Activar passkey' })).toBeInTheDocument()
    expect(dialogo()).not.toBeNull()
  })

  it('un error que no viene del backend muestra el texto genérico, no el mensaje crudo', async () => {
    localStorage.setItem('moni_faceid_dispositivo', '1')
    stubPush('default', null, new Error('AbortError: push service not available'))
    mockFetch({ 'GET /api/push/key': { key: 'AQID' } })
    renderWithProviders(<ActivarDispositivo />)
    await userEvent.click(await screen.findByRole('button', { name: 'Activar notificaciones' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('No se pudo activar. Puedes hacerlo desde Ajustes.')
    expect(screen.queryByText(/push service/)).toBeNull()
    expect(dialogo()).not.toBeNull()
  })

  it('sin autenticador de plataforma no ofrece la passkey', async () => {
    vi.mocked(webauthn.platformAuthenticatorIsAvailable).mockResolvedValue(false)
    stubPush()
    mockFetch()
    renderWithProviders(<ActivarDispositivo />)
    expect(await screen.findByRole('button', { name: 'Activar notificaciones' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Activar passkey' })).toBeNull()
  })

  it.each([
    ['con el permiso denegado', 'denied', null],
    ['ya suscrito', 'granted', { endpoint: 'x' }],
  ])('no ofrece notificaciones %s', async (_, permiso, suscripcion) => {
    stubPush(permiso, suscripcion)
    mockFetch()
    renderWithProviders(<ActivarDispositivo />)
    expect(await screen.findByRole('button', { name: 'Activar passkey' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Activar notificaciones' })).toBeNull()
  })
})
