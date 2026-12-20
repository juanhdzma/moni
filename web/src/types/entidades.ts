import type { Schemas } from './comun'
import type { operations } from './api.gen'

export type Transaccion = Schemas['Tx']
export type TxIn = Schemas['TxIn']
export type TxCrear = Schemas['TxCrear']

type QueryListado = NonNullable<operations['listar_tx_api_tx_get']['parameters']['query']>
export type ColTx = NonNullable<QueryListado['col']>
export type FiltrosTx = QueryListado

export type FilaTx = Schemas['FilaTx']
export type ListadoTx = Schemas['ListadoTx']
export type OpcionesTx = Schemas['OpcionesTx']

export type ModoPago = keyof Schemas['PagoSugerido']
export type Pasivo = Schemas['Pasivo']
type Escrito<T, K extends keyof T> = { [P in keyof T]: P extends K ? T[P] | string : T[P] }

export type PasivoIn = Escrito<Schemas['PasivoIn'], 'tasa_ea' | 'dia_cuota'>
export type PasivoCrear = Escrito<Schemas['PasivoCrear'], 'tasa_ea' | 'dia_cuota'>
export type PasivoPago = Schemas['PasivoPago']
export type PasivoAdelanto = Schemas['PasivoAdelanto']
export type ResumenPasivos = Schemas['ResumenPasivos']
export type PreviewPago = Schemas['PreviewPago']
export type PreviewAdelanto = Schemas['PreviewAdelanto']

export type Inversion = Schemas['Inversion']
export type InvIn = Escrito<Schemas['InvIn'], 'tasa_ea' | 'dia_pago'>
export type InvCrear = Escrito<Schemas['InvCrear'], 'tasa_ea' | 'dia_pago'>
export type InvRendimiento = Schemas['InvRendimiento']
export type InvAporte = Schemas['InvAporte']
export type InvRetiro = Schemas['InvRetiro']
export type InvValor = Schemas['InvValor']
export type ResumenInversiones = Schemas['ResumenInversiones']
export type PreviewAporte = Schemas['PreviewAporte']
export type PreviewValor = Schemas['PreviewValor']

export type Activo = Schemas['Activo']
export type ActivoIn = Schemas['ActivoIn']
export type ActivoCrear = Schemas['ActivoCrear']
export type ActivoVenta = Schemas['ActivoVenta']
export type ActivoValor = Schemas['ActivoValor']
export type ResumenActivos = Schemas['ResumenActivos']
export type PreviewVenta = Schemas['PreviewVenta']

export type PorCobrar = Schemas['PorCobrar']
export type CobrarIn = Schemas['CobrarIn']
export type CobrarCrear = Schemas['CobrarCrear']
export type Cobro = Schemas['Cobro']
export type Prestamo = Schemas['Prestamo']
export type ResumenPorCobrar = Schemas['ResumenPorCobrar']
export type ResumenMisActivos = Schemas['ResumenMisActivos']

export type Recurrente = Schemas['Recurrente']
export type RecIn = Schemas['RecIn']
export type ResumenRecurrentes = Schemas['ResumenRecurrentes']
