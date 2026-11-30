import { apiFetch } from '@/lib/api'
import type { Schemas } from '@/types/gen'

export const pushSoportado = (): boolean =>
  'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window

function claveABytes(b64: string) {
  const relleno = '='.repeat((4 - (b64.length % 4)) % 4)
  const raw = atob((b64 + relleno).replace(/-/g, '+').replace(/_/g, '/'))
  return Uint8Array.from(raw, (c) => c.charCodeAt(0))
}

const delNavegador = (mensaje: string) => (): never => {
  throw new Error(mensaje)
}

const leerSuscripcion = async (): Promise<PushSubscription | null> => {
  const reg = await navigator.serviceWorker.getRegistration()
  return reg ? reg.pushManager.getSubscription() : null
}

export const suscripcionActual = (): Promise<PushSubscription | null> =>
  leerSuscripcion().catch(delNavegador('No se pudieron revisar las notificaciones en este navegador'))

const NO_ACTIVADAS = 'No se pudieron activar las notificaciones en este navegador'

async function suscribir(clave: string): Promise<PushSubscription> {
  await navigator.serviceWorker.register('/sw.js')
  const reg = await navigator.serviceWorker.ready
  return reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: claveABytes(clave) })
}

export async function activarPush(): Promise<void> {
  if ((await Notification.requestPermission()) !== 'granted') throw new Error('Permiso de notificaciones denegado')
  const { key } = await apiFetch<Schemas['ClavePush']>('/api/push/key')
  const sub = await suscribir(key).catch(delNavegador(NO_ACTIVADAS))
  try {
    await apiFetch('/api/push/subscribe', { method: 'POST', body: sub.toJSON() })
  } catch (err) {
    await sub.unsubscribe().catch(() => false)
    throw err
  }
}

export async function desactivarPush(): Promise<void> {
  const sub = await suscripcionActual()
  if (!sub) return
  await apiFetch('/api/push/unsubscribe', { method: 'POST', body: { endpoint: sub.endpoint } })
  await sub.unsubscribe().catch(delNavegador('No se pudieron desactivar las notificaciones en este navegador'))
}

export type SuscripcionPush = Schemas['SuscripcionPush']

export async function cargarSuscripciones(): Promise<SuscripcionPush[]> {
  const actual = pushSoportado() ? await suscripcionActual().catch(() => null) : null
  return apiFetch<SuscripcionPush[]>('/api/push/suscripciones', { headers: actual ? { 'X-Moni-Push-Endpoint': actual.endpoint } : {} })
}

export const borrarSuscripcion = (id: number) => apiFetch<null>(`/api/push/suscripciones/${id}`, { method: 'DELETE' })

export const probarPush = (): Promise<Schemas['Ok']> =>
  apiFetch<Schemas['Ok']>('/api/push/test', { method: 'POST' })
