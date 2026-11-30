import { openConFila, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { cargarActivo } from '@/lib/api'
import type { Activo } from '@/types'
import { ActivoForm } from './ActivoForm'
import { ActivoValorForm } from './ActivoValorForm'
import { ActivoVentaForm } from './ActivoVentaForm'
import { ElegirNuevo } from './ElegirNuevo'

export function openNuevo(ctx: OpenerCtx): void {
  ctx.openModal('Nuevo', <ElegirNuevo />)
}

export function openActivoForm(ctx: OpenerCtx, activo: Activo | null = null, yaExistia = false): void {
  ctx.openModal(activo ? 'Editar bien' : 'Nuevo bien', <ActivoForm activo={activo} yaExistia={yaExistia} />)
}

export function openActivoFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarActivo(id), (a) => openActivoForm(ctx, a))
}

export function openActivoUpdateFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarActivo(id), (a) => ctx.openModal(a.textos.titulo_valor, <ActivoValorForm activo={a} />))
}

export function openActivoSellFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarActivo(id), (a) => ctx.openModal(a.textos.titulo_venta, <ActivoVentaForm activo={a} />))
}
