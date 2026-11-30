import type { Schemas } from '@/types/gen'
import { apiFetch, type AlAfectar } from './client'


export const cargarBackup = () => apiFetch<Schemas['Backup']>('/api/backup')
export const importarBackup = (payload: Record<string, unknown>, clave: string, onAfectadas?: AlAfectar) =>
  apiFetch<Schemas['ResultadoImport']>('/api/import', { method: 'POST', body: { ...payload, clave }, onAfectadas })
export const vaciarDatos = (clave: string, onAfectadas?: AlAfectar) =>
  apiFetch<Schemas['Ok']>('/api/truncate', { method: 'POST', body: { clave }, onAfectadas })
