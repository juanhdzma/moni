import { openConFila, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { cargarCartera } from '@/lib/api'
import { CarteraForm } from './CarteraForm'

export function openCarteraForm(ctx: OpenerCtx): void {
  openConFila(ctx, cargarCartera, (c) => ctx.openModal(c.titulo_modal, <CarteraForm cartera={c} />))
}
