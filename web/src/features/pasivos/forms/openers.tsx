import { openConFila, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { cargarPasivo } from '@/lib/api'
import type { Pasivo, ModoPago } from '@/types'
import { AdelantoForm } from './AdelantoForm'
import { PasivoForm } from './PasivoForm'
import { PagoForm } from './PagoForm'
import { TEXTOS } from '@/lib/textos'

export function openPasivoForm(ctx: OpenerCtx, d: Pasivo | null = null, yaExistia = false): void {
  ctx.openModal(d ? TEXTOS.pasivo.titulo_edicion : TEXTOS.pasivo.titulo_nuevo, <PasivoForm d={d} yaExistia={yaExistia} />)
}

export function openPasivoFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarPasivo(id), (d) => openPasivoForm(ctx, d))
}

export function openPasivoPayFormById(ctx: OpenerCtx, id: number, modo: ModoPago = 'cuota'): void {
  openConFila(ctx, () => cargarPasivo(id), (d) => ctx.openModal(d.frases.titulos_pago[modo] ?? '', <PagoForm d={d} modo={modo} />))
}

export function openPasivoAdelantoFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarPasivo(id), (d) => ctx.openModal(d.frases.titulo_adelanto, <AdelantoForm d={d} />))
}
