import type { Refinar, Schemas } from './gen'
import type { ActivoIn, CobrarIn, ColTx, PasivoIn, InvIn, RecIn, TxIn } from './entidades'

export type TipoTx = Schemas['Tx']['tipo']
export type TipoRec = Schemas['Recurrente']['tipo']
export type TasaTipo = Schemas['DefaultsMeta']['tipo_tasa']

export type Opcion<T extends string = string> = Refinar<Schemas['Opcion'], { value: T }>
export type OpcionConTono<T extends string = string> = Refinar<Schemas['OpcionConTono'], { value: T }>

export type TextoVacio = Schemas['TextoVacio']
export type Cartera = Schemas['Cartera']
export type Intro = Schemas['Intro']
export type PasoIntro = Schemas['PasoIntro']
export type Segmento = Schemas['Segmento']
export type Tono = Schemas['PreviewValor']['delta_tono']
export type Signo = Schemas['PreviewValor']['delta_signo']
export type Tasa = Schemas['EquivalenciaTasa']
export type Categorias = Schemas['Categorias']

export type Entidad = Schemas['MetaOut']['entidades'][number]

export type Estado = Schemas['Bootstrap']

export type CrudEntity = 'tx' | 'pasivo' | 'inv' | 'activo' | 'rec' | 'cobrar'

export interface CrudPayloads {
  tx: TxIn
  pasivo: PasivoIn
  inv: InvIn
  activo: ActivoIn
  rec: RecIn
  cobrar: CobrarIn
}

export type Frase = Schemas['Frase']

export type ResumenDashboard = Schemas['ResumenDashboard']
export type EsteMes = Schemas['EsteMes']
export type GastosPeriodo = Schemas['GastosPeriodo']
export type Movimientos = Schemas['Movimientos']
export type Evolucion = Schemas['Evolucion']

export type SerieEvolucion = Evolucion['serie']
export type PeriodoEvolucion = Evolucion['periodo']
export type PeriodoGastos = GastosPeriodo['periodo']

export type OperacionProxima = Schemas['OperacionProxima']
export type ProximasOperaciones = Schemas['ProximasOperaciones']
export type OpsOcultas = Schemas['OpsOcultas']

type ColumnaBase = Refinar<Schemas['ColumnaTx'], { dir_defecto: 1 | -1 }>
export type ColumnaOrdenable = Refinar<ColumnaBase, { col: ColTx; ordenable: true }>
export type ColumnaTransaccion = ColumnaOrdenable | Refinar<ColumnaBase, { ordenable: false }>

export type Meta = Refinar<Schemas['MetaOut'], { columnas_transaccion: ColumnaTransaccion[] }>
