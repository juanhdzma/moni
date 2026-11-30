import type { Cartera, Intro,
  Activo, Pasivo, Estado, FiltrosTx, Inversion, ListadoTx, Meta, OpcionesTx, Recurrente, ResumenActivos, ResumenPasivos,
  ResumenInversiones, ResumenRecurrentes, Transaccion, PorCobrar, ResumenMisActivos, ResumenPorCobrar,
} from '@/types'
import { get, query } from './client'

export const cargarMeta = () => get<Meta>('/api/meta')

export const cargarBootstrap = () => get<Estado>('/api/bootstrap')

export const cargarResumenPasivos = () => get<ResumenPasivos>('/api/pasivos/resumen')
export const cargarResumenInversiones = () => get<ResumenInversiones>('/api/inv/resumen')
export const cargarResumenActivos = () => get<ResumenActivos>('/api/activos/resumen')
export const cargarResumenRecurrentes = () => get<ResumenRecurrentes>('/api/rec/resumen')

export const cargarResumenPorCobrar = () => get<ResumenPorCobrar>('/api/por-cobrar/resumen')
export const cargarCartera = () => get<Cartera>('/api/cartera')
export const cargarIntro = () => get<Intro>('/api/intro')
export const cargarResumenMisActivos = () => get<ResumenMisActivos>('/api/mis-activos/resumen')

export const cargarOpcionesTx = (txId?: number) => get<OpcionesTx>(`/api/tx/opciones${query({ tx_id: txId })}`)
export const cargarListadoTx = (f: FiltrosTx = {}) => get<ListadoTx>(`/api/tx${query({ ...f })}`)

export const cargarTx = (id: number) => get<Transaccion>(`/api/tx/${id}`)
export const cargarPasivo = (id: number) => get<Pasivo>(`/api/pasivo/${id}`)
export const cargarInversion = (id: number) => get<Inversion>(`/api/inv/${id}`)
export const cargarRecurrente = (id: number) => get<Recurrente>(`/api/rec/${id}`)
export const cargarActivo = (id: number) => get<Activo>(`/api/activo/${id}`)
export const cargarPorCobrar = (id: number) => get<PorCobrar>(`/api/cobrar/${id}`)
