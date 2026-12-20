import type { components } from './api.gen'
import type { ActivoCrear, ActivoIn, CobrarCrear, CobrarIn, InvCrear, InvIn, PasivoCrear, PasivoIn, RecIn, TxCrear, TxIn } from './entidades'

export type Schemas = components['schemas']
export type Refinar<T, R> = Omit<T, keyof R> & R

export type TipoTx = Schemas['Tx']['tipo']
export type TipoRec = Schemas['Recurrente']['tipo']
export type TasaTipo = Schemas['DefaultsMeta']['tipo_tasa']

export type Opcion = Schemas['Opcion']
export type OpcionConTono<T extends string = string> = Refinar<Schemas['OpcionConTono'], { value: T }>

export type TextoVacio = Schemas['TextoVacio']
export type Cartera = Schemas['Cartera']
export type Intro = Schemas['Intro']
export type PasoIntro = Schemas['PasoIntro']
export type Segmento = Schemas['Segmento']
export type Tono = Schemas['Tono']
export type Signo = Schemas['Signo']
export type Tasa = Schemas['EquivalenciaTasa']
export type Categorias = Schemas['Categorias']

export type Entidad = Schemas['MetaOut']['entidades'][number]

export type Estado = Schemas['Bootstrap']

export interface CrudPayloads {
  tx: TxIn
  pasivo: PasivoIn
  inv: InvIn
  activo: ActivoIn
  rec: RecIn
  cobrar: CobrarIn
}

export type CrudEntity = keyof CrudPayloads

export interface CrudNuevos {
  tx: TxCrear
  pasivo: PasivoCrear
  inv: InvCrear
  activo: ActivoCrear
  rec: RecIn
  cobrar: CobrarCrear
}

export type Frase = Schemas['Frase']

export type ResumenDashboard = Schemas['ResumenDashboard']
export type EsteMes = Schemas['EsteMes']
export type GastosPeriodo = Schemas['GastosPeriodo']
export type Movimientos = Schemas['Movimientos']
export type Evolucion = Schemas['Evolucion']

export type SerieEvolucion = Schemas['DefaultsMeta']['serie_evolucion']
export type PeriodoEvolucion = Schemas['DefaultsMeta']['periodo_evolucion']
export type PeriodoGastos = Schemas['DefaultsMeta']['periodo_gastos']

export type OperacionProxima = Schemas['OperacionProxima']
export type ProximasOperaciones = Schemas['ProximasOperaciones']
export type OpsOcultas = Schemas['OpsOcultas']

export type ColumnaOrdenable = Schemas['ColumnaOrdenable']
export type ColumnaTransaccion = ColumnaOrdenable | Schemas['ColumnaFija']

export type Meta = Schemas['MetaOut']
