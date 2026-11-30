import type { Schemas } from '@/types/gen'
import { apiFetch, type AlAfectar } from './client'

export const vaciarDatos = (clave: string, onAfectadas?: AlAfectar) =>
  apiFetch<Schemas['Ok']>('/api/truncate', { method: 'POST', body: { clave }, onAfectadas })
