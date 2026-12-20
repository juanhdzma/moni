import { TEXTOS } from '@/lib/textos'
import { useState } from 'react'
import { FormFooter } from '@/controls/forms/FormFooter'
import { FormModal } from '@/controls/forms/FormModal'
import { MoneyField } from '@/controls/inputs/MoneyField'
import { cargarCartera, guardarCartera } from '@/lib/api'
import { entero, montoOpcional } from '@/lib/format'
import { openConFila, type OpenerCtx } from '@/shell/hooks/acciones/openers'
import { useAccionModal } from '@/shell/hooks/acciones/useGuardar'
import type { Cartera } from '@/types'

export function CarteraForm({ cartera }: { cartera: Cartera }) {
  const enviarAccion = useAccionModal()
  const [saldo, setSaldo] = useState(entero(cartera.saldo))
  const save = () => void enviarAccion((o) => guardarCartera(montoOpcional(saldo), o))

  return (
    <FormModal>
      <MoneyField id="m-saldo-cartera" label={cartera.label} value={saldo} onChange={setSaldo} hint={cartera.ayuda} conSigno />
      <FormFooter saveLabel={TEXTOS.comun.guardar} onSave={save} />
    </FormModal>
  )
}

export function openCarteraForm(ctx: OpenerCtx): void {
  openConFila(ctx, cargarCartera, (c) => ctx.openModal(c.titulo_modal, <CarteraForm cartera={c} />))
}
