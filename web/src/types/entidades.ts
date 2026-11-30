import type { Refinar, Schemas } from './gen'
import type { operations } from './api.gen'

export type Transaccion = Schemas['Tx']
export type TxIn = Schemas['TxIn']

type QueryListado = NonNullable<operations['listar_tx_api_tx_get']['parameters']['query']>
export type ColTx = NonNullable<QueryListado['col']>
export type FiltrosTx = Refinar<QueryListado, { dir?: 1 | -1 }>

export type FilaTx = Schemas['FilaTx']
export type ListadoTx = Refinar<Schemas['ListadoTx'], { pills: { campo: 'mes' | 'tipo' | 'cat'; label: string }[] }>
export type OpcionesTx = Schemas['OpcionesTx']

export type ModoPago = keyof Schemas['PagoSugerido']
export type Pasivo = Schemas['Pasivo']
export type PasivoIn = Schemas['PasivoIn'] & { crear_tx?: boolean }
export type PasivoPago = Schemas['PasivoPago']
export type PasivoAdelanto = Schemas['PasivoAdelanto']
export type ResumenPasivos = Schemas['ResumenPasivos']
export type PreviewPago = Schemas['PreviewPago']
export type PreviewAdelanto = Schemas['PreviewAdelanto']

export type Inversion = Schemas['Inversion']
export type InvIn = Schemas['InvIn']
export type InvRendimiento = Schemas['InvRendimiento']
export type InvAporte = Schemas['InvAporte']
export type InvRetiro = Schemas['InvRetiro']
export type InvValor = Schemas['InvValor']
export type ResumenInversiones = Schemas['ResumenInversiones']
export type PreviewAporte = Schemas['PreviewAporte']
export type PreviewValor = Schemas['PreviewValor']

export type Activo = Schemas['Activo']
export type ActivoIn = Schemas['ActivoIn']
export type ActivoVenta = Schemas['ActivoVenta']
export type ActivoValor = Schemas['ActivoValor']
export type ResumenActivos = Schemas['ResumenActivos']
export type PreviewVenta = Schemas['PreviewVenta']

export type PorCobrar = Schemas['PorCobrar']
export type CobrarIn = Schemas['CobrarIn'] & { crear_tx?: boolean }
export type Cobro = Schemas['Cobro']
export type Prestamo = Schemas['Prestamo']
export type ResumenPorCobrar = Schemas['ResumenPorCobrar']
export type ResumenMisActivos = Schemas['ResumenMisActivos']

export type Recurrente = Schemas['Recurrente']
export type RecIn = Schemas['RecIn']
export type ResumenRecurrentes = Schemas['ResumenRecurrentes']
