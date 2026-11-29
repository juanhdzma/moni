import { openConFila, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { cargarDeuda } from '@/lib/api'
import type { Deuda, ModoPago } from '@/types'
import { AdelantoForm } from './AdelantoForm'
import { DeudaForm } from './DeudaForm'
import { PagoForm } from './PagoForm'

export function openDeudaForm(ctx: OpenerCtx, d: Deuda | null = null): void {
  ctx.openModal(d ? 'Editar deuda' : 'Nueva deuda', <DeudaForm d={d} />)
}

export function openDeudaFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarDeuda(id), (d) => openDeudaForm(ctx, d))
}

export function openDeudaPayFormById(ctx: OpenerCtx, id: number, modo: ModoPago = 'cuota'): void {
  openConFila(ctx, () => cargarDeuda(id), (d) => ctx.openModal(d.frases.titulos_pago[modo] ?? '', <PagoForm d={d} modo={modo} />))
}

export function openDeudaAdelantoFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarDeuda(id), (d) => ctx.openModal(d.frases.titulo_adelanto, <AdelantoForm d={d} />))
}
