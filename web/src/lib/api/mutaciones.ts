import type {
  ActivoValor,
  ActivoVenta,
  CrudEntity,
  CrudNuevos,
  CrudPayloads,
  Cobro,
  Prestamo,
  PasivoAdelanto,
  PasivoPago,
  InvAporte,
  InvRendimiento,
  InvRetiro,
  InvValor,
} from '@/types'
import { apiFetch, type AlAfectar } from './client'

export interface OpcionesMutacion {
  onAfectadas?: AlAfectar
  opClave?: string | null
}

const conOpClave = <B extends object>(body: B, opClave?: string | null): B | (B & { op_clave: string }) =>
  opClave ? { ...body, op_clave: opClave } : body

const post = <T>(path: string, body: unknown, { onAfectadas }: OpcionesMutacion) =>
  apiFetch<T>(path, { method: 'POST', body, onAfectadas })

export const crearEntidad = <E extends CrudEntity>(entidad: E, body: CrudNuevos[E], o: OpcionesMutacion = {}) =>
  post(`/api/${entidad}`, entidad === 'tx' ? conOpClave(body, o.opClave) : body, o)

export const actualizarEntidad = <E extends CrudEntity>(entidad: E, id: number, body: CrudPayloads[E], { onAfectadas }: OpcionesMutacion = {}) =>
  apiFetch(`/api/${entidad}/${id}`, { method: 'PUT', body, onAfectadas })

export const borrarEntidad = (entidad: CrudEntity, id: number, { onAfectadas }: OpcionesMutacion = {}) =>
  apiFetch(`/api/${entidad}/${id}`, { method: 'DELETE', onAfectadas })

export const pagarPasivo = (id: number, body: PasivoPago, o: OpcionesMutacion = {}) =>
  post(`/api/pasivo/${id}/pago`, conOpClave(body, o.opClave), o)
export const adelantarPasivo = (id: number, body: PasivoAdelanto, o: OpcionesMutacion = {}) => post(`/api/pasivo/${id}/adelanto`, body, o)

export const guardarCartera = (saldo: number | undefined, { onAfectadas }: OpcionesMutacion = {}) =>
  apiFetch<null>('/api/cartera', { method: 'PUT', body: { saldo }, onAfectadas })

export const guardarIntro = (abierta: boolean, { onAfectadas }: OpcionesMutacion = {}) =>
  apiFetch('/api/intro', { method: 'PUT', body: { abierta }, onAfectadas })

export const registrarRendimiento = (id: number, body: InvRendimiento, o: OpcionesMutacion = {}) =>
  post(`/api/inv/${id}/rendimiento`, conOpClave(body, o.opClave), o)
export const aportarInversion = (id: number, body: InvAporte, o: OpcionesMutacion = {}) => post(`/api/inv/${id}/aporte`, body, o)
export const retirarInversion = (id: number, body: InvRetiro, o: OpcionesMutacion = {}) => post(`/api/inv/${id}/retiro`, body, o)
export const valorarInversion = (id: number, body: InvValor, o: OpcionesMutacion = {}) => post(`/api/inv/${id}/valor`, body, o)

export const valorarActivo = (id: number, body: ActivoValor, o: OpcionesMutacion = {}) => post(`/api/activo/${id}/valor`, body, o)
export const venderActivo = (id: number, body: ActivoVenta, o: OpcionesMutacion = {}) => post(`/api/activo/${id}/venta`, body, o)

export const registrarCobro = (id: number, body: Cobro, o: OpcionesMutacion = {}) =>
  post(`/api/cobrar/${id}/cobro`, conOpClave(body, o.opClave), o)
export const prestarMas = (id: number, body: Prestamo, o: OpcionesMutacion = {}) => post(`/api/cobrar/${id}/prestar`, body, o)

export const pausarRecurrente = (id: number, activo: boolean, o: OpcionesMutacion = {}) =>
  post(`/api/rec/${id}/pausar`, { activo }, o)
export const ocultarOperacion = (clave: string, o: OpcionesMutacion = {}) => post('/api/ops-ocultas', { clave }, o)
