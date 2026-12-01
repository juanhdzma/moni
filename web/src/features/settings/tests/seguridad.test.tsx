import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import * as webauthn from '@simplewebauthn/browser'
import { failure, mockFetch } from '@/test/mockFetch'
import { META } from '@/test/meta'
import { renderWithProviders } from '@/test/render'
import { useAuth } from '@/shell/providers/AuthProvider'
import { Seguridad } from '@/features/settings/Seguridad'

function Fase() {
  return <output aria-label="fase">{useAuth().fase}</output>
}

vi.mock('@simplewebauthn/browser', () => ({
  browserSupportsWebAuthn: vi.fn(() => true),
  platformAuthenticatorIsAvailable: vi.fn(() => Promise.resolve(true)),
  startAuthentication: vi.fn(),
  startRegistration: vi.fn(),
}))

const PASSKEYS = [{ id: 3, nombre: 'iPhone de Juan', detalle: 'Último uso: 2026-11-20 03:30', confirmar_eliminar: 'Confirma con tu clave para eliminar la passkey «iPhone de Juan».' }]
const SESIONES = [
  { id: 1, titulo: 'Esta sesión', detalle: '1.2.3.4 · clave · 2026-11-22 04:00', actual: true, confirmar_eliminar: 'Confirma con tu clave para revocar la sesión de «Safari».' },
  { id: 2, titulo: 'Chrome', detalle: '5.6.7.8 · passkey · 2026-11-11 04:00', actual: false, confirmar_eliminar: 'Confirma con tu clave para revocar la sesión de «Chrome».' },
]

beforeEach(() => {
  vi.clearAllMocks()
  localStorage.clear()
  vi.mocked(webauthn.browserSupportsWebAuthn).mockReturnValue(true)
  vi.mocked(webauthn.platformAuthenticatorIsAvailable).mockResolvedValue(true)
})
afterEach(() => vi.unstubAllGlobals())

describe('Seguridad', () => {
  it('lista passkeys y sesiones; la actual no se puede revocar', async () => {
    mockFetch({ 'GET /api/auth/passkeys': PASSKEYS, 'GET /api/auth/sesiones': SESIONES })
    renderWithProviders(<Seguridad />)
    expect(await screen.findByText('iPhone de Juan')).toBeInTheDocument()
    expect(await screen.findByText('Esta sesión')).toBeInTheDocument()
    expect(screen.getAllByRole('button', { name: 'Revocar' })).toHaveLength(1)
  })

  it('revocar una sesion hace DELETE con X-Moni-Request y recarga', async () => {
    const m = mockFetch({ 'GET /api/auth/passkeys': [], 'GET /api/auth/sesiones': SESIONES, 'DELETE /api/auth/sesiones/2': null })
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    await user.click(await screen.findByRole('button', { name: 'Revocar' }))
    expect(screen.getByRole('dialog')).toHaveTextContent(SESIONES[1]!.confirmar_eliminar)
    expect(m.callsTo('DELETE', '/api/auth/sesiones/2')).toHaveLength(0)
    await user.type(await screen.findByLabelText('Clave'), 'secreta{Enter}')
    await waitFor(() => expect(m.callsTo('DELETE', '/api/auth/sesiones/2')).toHaveLength(1))
    expect(m.callsTo('DELETE', '/api/auth/sesiones/2')[0]?.headers['X-Moni-Request']).toBe('1')
    expect(m.callsTo('DELETE', '/api/auth/sesiones/2')[0]?.body).toEqual({ clave: 'secreta' })
    await waitFor(() => expect(m.callsTo('GET', '/api/auth/sesiones')).toHaveLength(2))
  })

  it('eliminar un passkey pide la clave y la manda en el DELETE', async () => {
    const m = mockFetch({ 'GET /api/auth/passkeys': PASSKEYS, 'DELETE /api/auth/passkeys/3': null })
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    await user.click(await screen.findByRole('button', { name: 'Eliminar' }))
    expect(await screen.findByText(/eliminar la passkey «iPhone de Juan»/)).toBeInTheDocument()
    expect(m.callsTo('DELETE', '/api/auth/passkeys/3')).toHaveLength(0)
    await user.type(await screen.findByLabelText('Clave'), 'secreta{Enter}')
    await waitFor(() => expect(m.callsTo('DELETE', '/api/auth/passkeys/3')).toHaveLength(1))
    expect(m.callsTo('DELETE', '/api/auth/passkeys/3')[0]?.body).toEqual({ clave: 'secreta' })
    expect(m.callsTo('DELETE', '/api/auth/passkeys/3')[0]?.headers['X-Moni-Request']).toBe('1')
    await waitFor(() => expect(m.callsTo('GET', '/api/auth/passkeys')).toHaveLength(2))
  })

  it('agregar passkey pide la clave en un modal y manda clave y nombre', async () => {
    const credencial = { id: 'c', rawId: 'c', type: 'public-key', response: {}, clientExtensionResults: {} }
    vi.mocked(webauthn.startRegistration).mockResolvedValue(credencial as unknown as Awaited<ReturnType<typeof webauthn.startRegistration>>)
    const m = mockFetch({
      'POST /api/auth/passkey/registro/opciones': { challenge: 'r' },
      'POST /api/auth/passkey/registro/verificar': { ok: true, id: 9 },
    })
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    const campo = await screen.findByLabelText('Nombre del dispositivo')
    await user.clear(campo)
    await user.type(campo, '  MacBook  ')
    await user.click(screen.getByRole('button', { name: 'Agregar passkey' }))
    expect(m.callsTo('POST', '/api/auth/passkey/registro/opciones')).toHaveLength(0)
    await user.type(await screen.findByLabelText('Clave'), 'secreta{Enter}')
    await waitFor(() => expect(m.callsTo('POST', '/api/auth/passkey/registro/verificar')).toHaveLength(1))
    expect(m.callsTo('POST', '/api/auth/passkey/registro/opciones')[0]?.body).toEqual({ clave: 'secreta' })
    expect(m.callsTo('POST', '/api/auth/passkey/registro/opciones')[0]?.headers['X-Moni-Request']).toBe('1')
    expect(m.callsTo('POST', '/api/auth/passkey/registro/verificar')[0]?.body).toEqual({ ...credencial, nombre: 'MacBook' })
    expect(await screen.findByText('Passkey activada en este dispositivo')).toBeInTheDocument()
    await waitFor(() => expect(screen.queryByLabelText('Clave')).toBeNull())
    await waitFor(() => expect(m.callsTo('GET', '/api/auth/passkeys')).toHaveLength(2))
  })

  it('con el nombre en blanco no abre la confirmación', async () => {
    mockFetch()
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    const campo = await screen.findByLabelText('Nombre del dispositivo')
    await waitFor(() => expect(campo).toHaveValue(META.dispositivo))
    await user.clear(campo)
    await user.type(campo, '   ')
    await user.click(screen.getByRole('button', { name: 'Agregar passkey' }))
    expect(screen.queryByLabelText('Clave')).toBeNull()
  })

  it('una clave incorrecta (403) se muestra en el modal y no registra nada', async () => {
    const m = mockFetch({ 'POST /api/auth/passkey/registro/opciones': failure(403, 'Ingresa tu clave para confirmar esta acción') })
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    await user.click(await screen.findByRole('button', { name: 'Agregar passkey' }))
    await user.type(await screen.findByLabelText('Clave'), 'mala{Enter}')
    expect(await screen.findByRole('alert')).toHaveTextContent('Ingresa tu clave para confirmar esta acción')
    expect(webauthn.startRegistration).not.toHaveBeenCalled()
    expect(m.callsTo('POST', '/api/auth/passkey/registro/verificar')).toHaveLength(0)
  })

  it('un error del dispositivo al registrar se muestra en el modal', async () => {
    vi.mocked(webauthn.startRegistration).mockRejectedValue(new Error('El dispositivo canceló'))
    mockFetch({ 'POST /api/auth/passkey/registro/opciones': { challenge: 'r' } })
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    await user.click(await screen.findByRole('button', { name: 'Agregar passkey' }))
    await user.type(await screen.findByLabelText('Clave'), 'secreta{Enter}')
    expect(await screen.findByRole('alert')).toHaveTextContent('No se pudo usar la passkey en este dispositivo')
  })

  it('el nombre del dispositivo respeta meta.limites.nombre', async () => {
    mockFetch()
    renderWithProviders(<Seguridad />)
    await waitFor(async () => expect(await screen.findByLabelText('Nombre del dispositivo')).toHaveAttribute('maxlength', '40'))
  })

  it('sin soporte de passkeys no ofrece agregar', async () => {
    vi.mocked(webauthn.platformAuthenticatorIsAvailable).mockResolvedValue(false)
    mockFetch()
    renderWithProviders(<Seguridad />)
    expect(await screen.findByText(/no soporta passkeys/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Agregar passkey' })).toBeNull()
  })

  it('cerrar sesion hace POST /api/auth/logout y deja la pantalla sin sesion', async () => {
    const m = mockFetch({ 'POST /api/auth/logout': { ok: true } })
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    await user.click(await screen.findByRole('button', { name: 'Cerrar sesión' }))
    await waitFor(() => expect(m.callsTo('POST', '/api/auth/logout')).toHaveLength(1))
    expect(m.callsTo('POST', '/api/auth/logout')[0]?.headers['X-Moni-Request']).toBe('1')
  })

  it('si el logout falla no cambia de fase y muestra el error', async () => {
    mockFetch({ 'POST /api/auth/logout': failure(500, 'caído') })
    const user = userEvent.setup()
    renderWithProviders(
      <>
        <Seguridad />
        <Fase />
      </>,
    )
    await user.click(await screen.findByRole('button', { name: 'Cerrar sesión' }))
    expect(await screen.findByRole('alert')).toBeInTheDocument()
    expect(screen.getByLabelText('fase')).toHaveTextContent('autenticado')
  })
})

describe('Seguridad: textos del backend', () => {
  it('pinta titulo y detalle de cada sesion y passkey', async () => {
    mockFetch({
      'GET /api/auth/passkeys': [{ ...PASSKEYS[0], detalle: 'Usada ayer' }],
      'GET /api/auth/sesiones': SESIONES.map((s) => ({ ...s, titulo: `Equipo ${s.id}`, detalle: `Detalle ${s.id}` })),
    })
    renderWithProviders(<Seguridad />)
    expect(await screen.findByText('Equipo 2')).toBeInTheDocument()
    expect(screen.getByText('Equipo 1')).toBeInTheDocument()
    expect(screen.getByText('Detalle 2')).toBeInTheDocument()
    expect(screen.getByText('Usada ayer')).toBeInTheDocument()
  })

  it('propone el nombre de dispositivo de meta y lo interpola en la confirmacion', async () => {
    mockFetch()
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    await waitFor(() => expect(screen.getByLabelText('Nombre del dispositivo')).toHaveValue(META.dispositivo))
    await user.click(screen.getByRole('button', { name: 'Agregar passkey' }))
    expect(await screen.findByText(META.textos.seguridad.confirmar_agregar.replace('{nombre}', META.dispositivo))).toBeInTheDocument()
  })

  it('revocar muestra el mensaje de estado de meta', async () => {
    mockFetch({ 'GET /api/auth/sesiones': SESIONES.map((s) => ({ ...s, titulo: 't', detalle: 'd' })), 'DELETE /api/auth/sesiones/2': null })
    const user = userEvent.setup()
    renderWithProviders(<Seguridad />)
    await user.click(await screen.findByRole('button', { name: 'Revocar' }))
    await user.type(await screen.findByLabelText('Clave'), 'secreta{Enter}')
    expect(await screen.findByText('Sesión revocada')).toBeInTheDocument()
  })
})
