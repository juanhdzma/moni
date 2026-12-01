import { openConFila, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { cargarPorCobrar } from '@/lib/api'
import type { PorCobrar } from '@/types'
import { MovimientoCobrarForm } from './MovimientoCobrarForm'
import { PorCobrarForm } from './PorCobrarForm'

export function openPorCobrarForm(ctx: OpenerCtx, fila: PorCobrar | null = null, yaExistia = false): void {
  ctx.openModal(fila ? 'Editar préstamo' : 'Nuevo préstamo', <PorCobrarForm fila={fila} yaExistia={yaExistia} />)
}

export function openPorCobrarFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarPorCobrar(id), (f) => openPorCobrarForm(ctx, f))
}

export function openCobroFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarPorCobrar(id), (f) => ctx.openModal(f.textos.titulo_cobro, <MovimientoCobrarForm fila={f} modo="cobro" />))
}

export function openPrestarFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarPorCobrar(id), (f) => ctx.openModal(f.textos.titulo_prestar, <MovimientoCobrarForm fila={f} modo="prestar" />))
}
