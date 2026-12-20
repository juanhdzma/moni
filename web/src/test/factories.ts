import { formatearCop } from '@/lib/format'
import type { Activo, Categorias, Pasivo, Estado, Inversion, Recurrente, Transaccion } from '@/types'
import { registrarFilas, type Filas } from './filas'

export const tx = (
  tipo: Transaccion['tipo'],
  categoria: string,
  monto: number,
  extra: Partial<Transaccion> = {},
): Transaccion => ({
  id: 0,
  tipo,
  categoria,
  monto,
  monto_firmado: tipo === 'ingreso' ? monto : -monto,
  monto_signo: tipo === 'ingreso' ? '+' : '−',
  fecha: '2026-08-01',
  descripcion: '',
  notas: '',
  tarjeta_id: null,
  metodo_pago: 'Efectivo / Débito',
  editable: true,
  tono: tipo === 'ingreso' ? 'ingreso' : tipo === 'gasto' ? 'gasto' : 'neutro',
  icono_url: '/assets/icons/efectivo.svg',
  ...extra,
})

const confirmar = (nombre: string) => `¿Eliminar "${nombre}"?`

export const frasesConNombre = (nombre: string) => ({
  titulos_pago: { cuota: `Pagar cuota · ${nombre}`, abono: `Abonar · ${nombre}`, liquidar: `Liquidar · ${nombre}` },
  titulo_adelanto: `Pedir adelanto · ${nombre}`,
  confirmar_eliminar: confirmar(nombre),
})

export const pasivo = (extra: Partial<Pasivo> = {}): Pasivo => ({
  id: 1,
  nombre: 'Pasivo',
  monto_inicial: 0,
  saldo_actual: 0,
  tasa_ea: 0,
  cuota_mensual: 0,
  fecha_inicio: '',
  fecha_formulario: extra.fecha_inicio?.slice(0, 10) ?? '',
  proxima_cuota: '',
  clase_pasivo: 'prestamo',
  pago: {
    cuota: { monto: null, nuevo_saldo: null, hint: 'Ingresa cuánto pagaste.' },
    abono: { monto: null, nuevo_saldo: null, hint: 'Ingresa cuánto abonaste.' },
    liquidar: { monto: 0, nuevo_saldo: 0, hint: 'Ajusta si el banco cobra intereses adicionales al cancelar.' },
  },
  cupo: 0,
  franquicia: '',
  progreso_pct: 0,
  tono_progreso: 'negativo',
  tiene_cupo: false,
  uso_pct: 0,
  tono_uso: 'positivo',
  icono_url: '/assets/franquicias/otra.svg',
  modos_disponibles: ['cuota', 'abono', 'liquidar'],
  dia_cuota: null,
  frases: {
    saldo_texto: '$0',
    saldo_nota: null,
    saldo_tono: 'pasivos',
    detalle: '',
    meses_restantes_texto: null,
    progreso_texto: '',
    intereses_texto: null,
    intereses_ayuda: '',
    intereses_saldada_texto: null,
    disponible_texto: null,
    saldada_badge: 'Saldado',
    capital_pagado_texto: 'capital total pagado',
    columnas: [],
    ...frasesConNombre(extra.nombre ?? 'Pasivo'),
  },
  ...extra,
})

export const inversion = (extra: Partial<Inversion> = {}): Inversion => ({
  id: 1,
  nombre: 'Inv',
  tipo: 'variable',
  monto_invertido: 0,
  valor_actual: 0,
  tasa_ea: null,
  fecha_inicio: '',
  fecha_formulario: extra.fecha_inicio?.slice(0, 10) || '2026-08-20',
  pago: null,
  dia_pago: null,
  ganancia: 0,
  ganancia_tono: 'neutro',
  ganancia_signo: '',
  ganancia_pct: 0,
  monto_retiro_total: 0,
  accion_principal: 'valor',
  proximo_pago: null,
  rendimiento_esperado: null,
  desactualizado: null,
  texto_tasa: null,
  capitaliza_default: false,
  textos: {
    invertido: 'Invertido',
    desde: extra.fecha_inicio ? `Desde ${extra.fecha_inicio}` : null,
    titulo_rendimiento: `Registrar rendimiento · ${extra.nombre ?? 'Inv'}`,
    titulo_valor: `Actualizar valor · ${extra.nombre ?? 'Inv'}`,
    titulo_aporte: `Invertir más · ${extra.nombre ?? 'Inv'}`,
    titulo_retiro: `Retirar · ${extra.nombre ?? 'Inv'}`,
    confirmar_eliminar: confirmar(extra.nombre ?? 'Inv'),
  },
  ...extra,
})

export const activo = (extra: Partial<Activo> = {}): Activo => ({
  id: 1,
  nombre: 'Activo',
  valor_inicial: 0,
  valor_actual: 0,
  fecha_adquisicion: '',
  fecha_formulario: extra.fecha_adquisicion?.slice(0, 10) || '2026-08-20',
  cambio: 0,
  cambio_tono: 'neutro',
  cambio_signo: '',
  cambio_pct: 0,
  desactualizado: null,
  textos: {
    compra: 'Compra',
    desde: extra.fecha_adquisicion ? `Adquirido ${extra.fecha_adquisicion}` : null,
    titulo_valor: `Actualizar valor · ${extra.nombre ?? 'Activo'}`,
    titulo_venta: `Vender · ${extra.nombre ?? 'Activo'}`,
    confirmar_eliminar: confirmar(extra.nombre ?? 'Activo'),
  },
  ...extra,
})

export const recurrente = (extra: Partial<Recurrente> = {}): Recurrente => ({
  id: 1,
  nombre: 'Rec',
  tipo: 'gasto',
  monto: 0,
  frecuencia: 'mensual',
  activo: true,
  fecha_inicio: '',
  fecha_formulario: extra.fecha_inicio?.slice(0, 10) ?? '',
  notas: '',
  categoria_sugerida: 'Servicios',
  mensual: 0,
  mensual_tono: 'gasto',
  proximo_pago: null,
  textos: {
    detalle: `Mensual · ${formatearCop(extra.monto ?? 0, '$')}`,
    accion_alternar: (extra.activo ?? true) ? 'Pausar' : 'Activar',
    aria_alternar: `${(extra.activo ?? true) ? 'Pausar' : 'Activar'}: ${extra.nombre ?? 'Rec'}`,
    titulo_registrar: `Registrar · ${extra.nombre ?? 'Rec'}`,
    confirmar_eliminar: confirmar(extra.nombre ?? 'Rec'),
  },
  ...extra,
})

const sistema = (nombre: string) => ({ nombre, sistema: true })

export const categoriasBase = (): Categorias => ({
  ingreso: ['Crédito recibido', 'Avance de tarjeta', 'Intereses', 'Dividendos', 'Venta activos', 'Retiro inversión'].map(sistema),
  gasto: ['Inversión', 'Compra activos'].map(sistema),
  transfer: ['Pago pasivo'].map(sistema),
})

export const estado = (extra: Partial<Estado> & Filas = {}): Estado => {
  const { transacciones, pasivos, inversiones, activos, recurrentes, ...bootstrap } = extra
  registrarFilas({ transacciones, pasivos, inversiones, activos, recurrentes })
  return {
    hoy: '2026-08-20',
    categorias: categoriasBase(),
    alertas: { activos: false, texto_activos: '' },
    mostrar_intro: false,
    ...bootstrap,
  }
}

export const estadoVacio = (): Estado => ({
  hoy: '',
  categorias: { ingreso: [], gasto: [], transfer: [] },
  alertas: { activos: false, texto_activos: '' },
  mostrar_intro: false,
})
