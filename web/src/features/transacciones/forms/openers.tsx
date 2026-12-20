import { openConFila, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { cargarTx } from '@/lib/api'
import type { Transaccion } from '@/types'
import { TxForm } from './TxForm'
import { TEXTOS } from '@/lib/textos'

export function openTxForm(ctx: OpenerCtx, tx: Transaccion | null = null): void {
  ctx.openModal(tx ? TEXTOS.transacciones.titulo_edicion : TEXTOS.transacciones.boton_nuevo, <TxForm tx={tx} />)
}

export function openTxFormById(ctx: OpenerCtx, id: number): void {
  openConFila(ctx, () => cargarTx(id), (tx) => {
    if (tx.editable) openTxForm(ctx, tx)
  })
}
