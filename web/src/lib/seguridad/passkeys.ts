import {
  browserSupportsWebAuthn,
  platformAuthenticatorIsAvailable,
  startAuthentication,
  startRegistration,
  type PublicKeyCredentialCreationOptionsJSON,
  type PublicKeyCredentialRequestOptionsJSON,
} from '@simplewebauthn/browser'
import { apiFetch } from '@/lib/api'
import { escribirStorage, leerStorage } from '@/lib/storage'
import type { Schemas } from '@/types/gen'

const CLAVE_DISPOSITIVO = 'moni_faceid_dispositivo'
const CLAVE_OFERTA = 'moni_faceid_oferta'

export function esCancelacion(err: unknown): boolean {
  if (!(err instanceof Error)) return false
  const code = (err as { code?: unknown }).code
  return err.name === 'NotAllowedError' || err.name === 'AbortError' || code === 'ERROR_CEREMONY_ABORTED'
}

function enEspanol(err: unknown): never {
  const cancelada = esCancelacion(err)
  const yaRegistrada = err instanceof Error && err.name === 'InvalidStateError'
  const error = new Error(
    cancelada ? 'Cancelaste la operación con la passkey' : yaRegistrada ? 'Este dispositivo ya tiene una passkey registrada' : 'No se pudo usar la passkey en este dispositivo',
  )
  if (cancelada) error.name = 'AbortError'
  throw error
}

export const dispositivoTienePasskey = (): boolean => leerStorage(CLAVE_DISPOSITIVO) === '1'

export const ofertaYaMostrada = (): boolean => leerStorage(CLAVE_OFERTA) === '1'
export const marcarOfertaMostrada = (): void => escribirStorage(CLAVE_OFERTA, '1')

export async function passkeysDisponibles(): Promise<boolean> {
  try {
    return browserSupportsWebAuthn() && (await platformAuthenticatorIsAvailable())
  } catch {
    return false
  }
}

export async function loginConPasskey(): Promise<void> {
  const optionsJSON = await apiFetch<PublicKeyCredentialRequestOptionsJSON>('/api/auth/passkey/login/opciones', { method: 'POST' })
  const credencial = await startAuthentication({ optionsJSON }).catch(enEspanol)
  await apiFetch<Schemas['Ok']>('/api/auth/passkey/login/verificar', { method: 'POST', body: credencial })
}

export async function registrarPasskey(nombre: string, clave: string): Promise<number> {
  const optionsJSON = await apiFetch<PublicKeyCredentialCreationOptionsJSON>('/api/auth/passkey/registro/opciones', {
    method: 'POST',
    body: { clave },
  })
  const credencial = await startRegistration({ optionsJSON }).catch(enEspanol)
  const { id } = await apiFetch<Schemas['PasskeyCreado']>('/api/auth/passkey/registro/verificar', {
    method: 'POST',
    body: { ...credencial, nombre },
  })
  escribirStorage(CLAVE_DISPOSITIVO, '1')
  return id
}
