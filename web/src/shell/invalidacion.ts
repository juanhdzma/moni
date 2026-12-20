import { cargarMetaUnaVez } from '@/shell/hooks/datos/useMeta'
import type { Entidad } from '@/types'

export type { Entidad }

export type Versiones = Partial<Record<Entidad, number>>

export const VERSIONES_INICIALES: Versiones = {}

export async function afectaAlBootstrap(afectadas: Entidad[]): Promise<boolean> {
  const { entidades_del_bootstrap } = await cargarMetaUnaVez()
  return afectadas.some((e) => entidades_del_bootstrap.includes(e))
}

const sonEntidades = (nombres: string[], entidades: Entidad[]): nombres is Entidad[] =>
  nombres.every((n) => entidades.some((e) => e === n))

export async function entidadesDeHeader(valor: string | null): Promise<Entidad[]> {
  const { entidades } = await cargarMetaUnaVez()
  if (valor === null) return entidades
  const nombres = valor.split(',').filter((n) => n.trim() !== '').map((n) => n.trim())
  return sonEntidades(nombres, entidades) ? nombres : entidades
}

export function subirVersiones(actuales: Versiones, afectadas: Entidad[]): Versiones {
  const nuevas = { ...actuales }
  for (const e of afectadas) nuevas[e] = (nuevas[e] ?? 0) + 1
  return nuevas
}

export const firmaDeVersiones = (versiones: Versiones, entidades: Entidad[]): string =>
  entidades.map((e) => versiones[e] ?? 0).join('.')

export const DEPENDENCIAS_DE_VISTA = {
  resumenDashboard: ['transacciones', 'pasivos', 'inversiones', 'activos', 'porCobrar', 'cartera'],
  evolucion: ['transacciones', 'pasivos', 'inversiones', 'activos', 'porCobrar', 'cartera'],
  esteMes: ['transacciones'],
  gastos: ['transacciones'],
  movimientos: ['transacciones'],
  proximasOperaciones: ['pasivos', 'inversiones', 'recurrentes', 'porCobrar', 'opsOcultas'],
  opsOcultas: ['opsOcultas', 'pasivos', 'inversiones', 'recurrentes', 'porCobrar'],
  listadoTransacciones: ['transacciones', 'pasivos', 'categorias'],
  opcionesTransaccion: ['pasivos', 'categorias'],
  resumenPasivos: ['pasivos'],
  resumenInversiones: ['inversiones'],
  resumenActivos: ['activos'],
  resumenPorCobrar: ['porCobrar'],
  resumenMisActivos: ['inversiones', 'activos', 'porCobrar', 'transacciones', 'cartera'],
  cartera: ['transacciones', 'cartera'],
  intro: ['pasivos', 'inversiones', 'activos', 'porCobrar', 'recurrentes', 'transacciones', 'cartera'],
  resumenRecurrentes: ['recurrentes', 'categorias'],
} satisfies Record<string, Entidad[]>
