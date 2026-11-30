export type AlAfectar = (header: string | null) => void

interface ApiFetchOptions {
  method?: string
  headers?: Record<string, string>
  body?: unknown
  onAfectadas?: AlAfectar
}

const SIN_CONEXION = 'No se pudo conectar con el servidor. Revisa tu conexión e intenta de nuevo.'
const RESPUESTA_INVALIDA = 'El servidor respondió algo que no se pudo leer'

const sinDetalle = (status: number): string => `No se pudo completar la solicitud (error ${status})`

function mensajeDeError(j: unknown, status: number): string {
  const msg = sinDetalle(status)
  if (typeof j !== 'object' || j === null || !('detail' in j)) return msg
  const detail = j.detail
  if (Array.isArray(detail)) {
    return (detail as unknown[])
      .map((d) => (typeof d === 'object' && d !== null && 'msg' in d ? String(d.msg) : ''))
      .join(', ')
  }
  return typeof detail === 'string' && detail ? detail : msg
}

interface Bloqueo {
  reintentarEnS: number
  texto: string
}

export class ApiError extends Error {
  readonly status: number
  readonly reintentarEnS: number | null
  readonly textoBloqueo: string | null

  constructor(message: string, status: number, bloqueo: Bloqueo | null = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.reintentarEnS = bloqueo?.reintentarEnS ?? null
    this.textoBloqueo = bloqueo?.texto ?? null
  }
}

interface AuthEvents {
  noAutenticado: () => void
  bloqueada: (texto: string) => void
}

let authEvents: AuthEvents | null = null

export function setAuthEvents(events: AuthEvents | null): void {
  authEvents = events
}

const RUTAS_DE_LOGIN = ['/api/auth/login', '/api/auth/passkey/login/', '/api/auth/estado']

const esRutaDeLogin = (path: string): boolean => RUTAS_DE_LOGIN.some((r) => path.startsWith(r))

function datosDeBloqueo(j: unknown, mensaje: string): Bloqueo | null {
  const { reintentar_en_s, texto } = Object(j) as Record<string, unknown>
  const reintentarEnS = Number(reintentar_en_s)
  if (!Number.isFinite(reintentarEnS) || reintentarEnS <= 0) return null
  return { reintentarEnS: Math.ceil(reintentarEnS), texto: typeof texto === 'string' && texto ? texto : mensaje }
}

export async function apiFetch<T = unknown>(path: string, opts: ApiFetchOptions = {}): Promise<T> {
  const method = opts.method ?? 'GET'
  const headers: Record<string, string> = { ...opts.headers }
  if (method !== 'GET') headers['X-Moni-Request'] = '1'
  if (opts.body !== undefined) headers['Content-Type'] = 'application/json'

  const res = await fetch(path, {
    method,
    headers,
    body: JSON.stringify(opts.body),
  }).catch(() => {
    throw new ApiError(SIN_CONEXION, 0)
  })
  if (!res.ok) {
    let msg: string
    let bloqueo: Bloqueo | null = null
    try {
      const j: unknown = await res.json()
      msg = mensajeDeError(j, res.status)
      bloqueo = res.status === 403 ? datosDeBloqueo(j, msg) : null
    } catch {
      msg = sinDetalle(res.status)
    }
    if (bloqueo !== null) authEvents?.bloqueada(bloqueo.texto)
    else if (res.status === 401 && !esRutaDeLogin(path)) authEvents?.noAutenticado()
    throw new ApiError(msg, res.status, bloqueo)
  }
  opts.onAfectadas?.(res.headers.get('X-Moni-Afectadas'))
  if (res.status === 204) return null as T
  return (await res.json().catch(() => {
    throw new ApiError(RESPUESTA_INVALIDA, res.status)
  })) as T
}

export function query(params: Record<string, string | number | undefined>): string {
  const q = new URLSearchParams()
  for (const [k, v] of Object.entries(params)) if (v !== undefined) q.set(k, String(v))
  const s = q.toString()
  return s ? `?${s}` : ''
}

export const get = <T>(path: string) => apiFetch<T>(path)
export const post = <T>(path: string, body: unknown) => apiFetch<T>(path, { method: 'POST', body })
